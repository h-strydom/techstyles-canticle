"""EXP-20261225-06: in how many rooms the soldiers get inside the palisade."""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from first_tests.evidence import EvidenceError, Played, Verdict, gaps, middle

WITHOUT, RULE, GAP, ATTACK_MOVE, PLAIN_MOVE, ONE_SOLDIER = range(6)
SPEEDS = (2, 8)
MATCHES = 2  # at each speed
ROOMS = {WITHOUT: 10, RULE: 10, GAP: 4}  # in a match
SOLDIERS = 10  # in a room
IN_TIME = 120_000
HELPED, NOT_ENOUGH, NEEDS_HELP, NEEDS_NONE = 18, 10, 2, 18  # of 20 rooms
GOES_AROUND, DOES_NOT = 7, 1  # of 8 rooms


@dataclass(frozen=True)
class Room:
    """What happened in one room. Times are game milliseconds after the order, and -1 for never."""

    turn: int
    number: int
    place: int
    way: int
    direction: int
    attacker: int
    missing: int  # pieces of the palisade before the order
    inside_at: int
    first_hit: int
    helped: int  # how often the rule gave its order
    fallen: int
    alive: int

    @property
    def inside(self) -> bool:
        """Whether a soldier was inside in time."""
        return 0 <= self.inside_at <= IN_TIME


def rooms_of(match: Played) -> list[Room]:
    """Read all rooms of a match.

    Raises:
        EvidenceError: The script did not come to its end.
    """
    if len(match.values("done")) != 1:
        raise EvidenceError(f"{match.name}: the script did not come to its end.")
    return [Room(*values) for values in match.numbers("room")]


def why_left_out(match: Played) -> str | None:
    """Say why a match does not count and is played again, or return None."""
    if match.wrong_speed:
        return "it ran at another speed than the batch asks for"
    rooms = rooms_of(match)
    found = Counter(room.way for room in rooms)
    if found != ROOMS:
        return f"its rooms are not those of the plan: {dict(found)}"
    broken = [f"{room.turn}/{room.number}" for room in rooms if room.missing]
    if broken:
        return f"a palisade was not as planned in room {', '.join(broken)}"
    dead = [f"{room.turn}/{room.number}" for room in rooms if room.alive < SOLDIERS]
    return f"soldiers died in room {', '.join(dead)}" if dead else None


def _counted(matches: Sequence[Played], speed: int) -> list[Room] | None:
    counted = [match for match in matches if match.speed == speed and why_left_out(match) is None]
    return [room for match in counted for room in rooms_of(match)] if len(counted) == MATCHES else None


def _inside(rooms: Sequence[Room], way: int) -> int:
    return sum(room.inside for room in rooms if room.way == way)


def judge(matches: Sequence[Played]) -> Verdict:
    """Apply the marks of the plan. They have to hold at each speed, and the speeds are never added up."""
    rooms = [_counted(matches, speed) for speed in SPEEDS]
    if any(each is None for each in rooms):
        return Verdict("undecided", "a match is missing")
    without = [_inside(each, WITHOUT) for each in rooms if each]
    rule = [_inside(each, RULE) for each in rooms if each]
    why = f"inside at speeds {SPEEDS}: without the rule {without} of 20, with it {rule} of 20"
    if all(each >= NEEDS_NONE for each in without):
        return Verdict("fail", f"No help is needed: {why}")
    if all(each <= NOT_ENOUGH for each in rule):
        return Verdict("fail", f"The rule is not enough: {why}")
    if all(each >= HELPED for each in rule) and all(each <= NEEDS_HELP for each in without):
        return Verdict("pass", f"Help is needed, and the rule is enough: {why}")
    return Verdict("undecided", why)


def judge_gap(matches: Sequence[Played]) -> str:
    """Say whether soldiers without the rule go around to a gap. This changes neither pass nor fail."""
    rooms = [_counted(matches, speed) for speed in SPEEDS]
    if any(each is None for each in rooms):
        return "open: a match is missing"
    inside = [_inside(each, GAP) for each in rooms if each]
    if all(each >= GOES_AROUND for each in inside):
        return f"they go around: {inside} of 8"
    if all(each <= DOES_NOT for each in inside):
        return f"they do not: {inside} of 8"
    return f"open: {inside} of 8"


def describe(match: Played) -> dict[str, object]:
    """Return the numbers of one match, by the way that the soldiers were led."""
    names = {
        WITHOUT: "without the rule",
        RULE: "with the rule",
        GAP: "with a gap",
        ATTACK_MOVE: "check: attack-move past an enemy",
        PLAIN_MOVE: "check: plain move past an enemy",
        ONE_SOLDIER: "check: one soldier to a closed square",
    }
    numbers: dict[str, object] = {"speed": match.speed, "between two runs": gaps(match)}
    rooms = rooms_of(match)
    for way in sorted({room.way for room in rooms}):
        some = [room for room in rooms if room.way == way]
        times = [room.inside_at for room in some if room.inside]
        numbers[names[way]] = {
            "rooms": len(some),
            "inside": len(times),
            "middle time until inside": middle(times) if times else None,
            "damaged something": sum(room.first_hit >= 0 for room in some),
            "damaged something first": sum(
                room.first_hit >= 0 and not 0 <= room.inside_at <= room.first_hit for room in some
            ),
            "orders of the rule": sum(room.helped for room in some),
            "pieces that fell": sum(room.fallen for room in some),
            "missing pieces": sum(room.missing for room in some),
        }
    return numbers
