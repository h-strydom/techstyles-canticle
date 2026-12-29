"""Holds what was written down against what the settings of an opponent ask."""

import itertools

from script_model.opponents import LEVELS, Opponent, RaidPlan
from script_model.play import END, TOLD, Left, Record

EARLY = 4  # Seconds a first group may leave before its minute: two passes.
LATE = 60  # And after it, until he has picked, or his passengers are aboard.
GAP = 15 * 60  # A wave is called home after 15 minutes (waves.py), so no longer may pass beyond his pause.
GROUP_HOLDS = 40
RAIDS = ("raid", "raid-two")

type Faults = list[tuple[str, str]]  # Which check, and what was seen.


def judge(opponent: Opponent, level: str, record: Record) -> Faults:
    faults: Faults = []
    for part, groups in (("attack", ("wave",)), ("landing", ("landing",)), ("raids", RAIDS)):
        if part in opponent.settings:
            left = [each for each in record.left if each.group in groups]
            faults += _times(opponent, level, part, left, record.spare) + _sizes(opponent, level, part, left)
    faults += _guards(opponent, record)
    faults += [("called", record.not_called)] if record.not_called else []
    faults += [("hero", each) for each in record.heroes[:1]]
    faults += [("orders", record.crossed[0])] if record.crossed else []
    faults += [("to and fro", f"sent back and forth in minutes 10 to 20: {each}") for each in record.tossed]
    faults += [("mark", record.unmarked[0])] if record.unmarked else []
    return faults


def _raids(opponent: Opponent) -> RaidPlan:
    assert opponent.raids, f"{opponent.name} has no raids."
    return opponent.raids


def first_due(opponent: Opponent, level: str, part: str) -> int:
    """Give the second at which the first group of this part is due, with the triggers sent at `TOLD`."""
    numbers = opponent.numbers(level)
    if part == "raids":
        return int(_raids(opponent)["first"][-LEVELS[level]] * 60)
    if part == "landing":
        return numbers["gl-landing-starts"]
    attack = opponent.settings.get("attack", {})
    if "follows" in attack:
        return TOLD
    if attack.get("after") == "war":
        return TOLD + numbers["gl-first"]
    return max(numbers["gl-first"], TOLD) if attack.get("after") == "town" else numbers["gl-first"]


def _pause(opponent: Opponent, level: str, part: str) -> int:
    if part == "raids":
        return int(_raids(opponent)["pause"] * 60)
    return opponent.numbers(level).get("gl-landing-rests" if part == "landing" else "gl-pause", 0)


def _times(opponent: Opponent, level: str, part: str, left: list[Left], record_spare: bool) -> Faults:
    due, name = first_due(opponent, level, part), f"{part} first"
    waits = part == "landing" and "event-detected trigger" in opponent.text
    due = max(due, TOLD) if waits else due
    if due > END - LATE:
        return []
    if not left:
        return [(name, f"none has left in {END // 60} minutes, due at {_clock(due)}")]
    first = left[0].second
    if not due - EARLY <= first <= due + LATE:
        return [(name, f"at {_clock(first)}, due at {_clock(due)}")]
    # One who follows a thing stays with it, and who has nobody left to send has ended by that.
    if "follows" in opponent.settings.get("attack", {}) or not record_spare:
        return []
    seconds = [each.second for each in left] + [END]
    limit = _pause(opponent, level, part) + GAP
    gaps = [(a, b) for a, b in itertools.pairwise(seconds) if b - a > limit]
    return [(f"{part} goes on", f"nothing from {_clock(a)} to {_clock(b)}") for a, b in gaps[:1]]


def _largest(opponent: Opponent, level: str, part: str) -> int:
    numbers = opponent.numbers(level)
    if part == "raids":
        return _raids(opponent)["size"][-LEVELS[level]][1]
    if part == "landing":
        return opponent.settings.get("landing", {}).get("size", GROUP_HOLDS) + GROUP_HOLDS // 8
    allowed = max(numbers.get("gl-largest", 0), numbers.get("gl-wave-size", 0))
    if level == "hard":  # A rich one sends more from minute 15, up to twice as many (surplus.py).
        allowed *= 2
    return min(allowed, GROUP_HOLDS) if allowed else GROUP_HOLDS


def _sizes(opponent: Opponent, level: str, part: str, left: list[Left]) -> Faults:
    largest = _largest(opponent, level, part)
    over = [each for each in left if each.size > largest]
    faults = [(f"{part} size", f"{each.size} at {_clock(each.second)}, at most {largest}") for each in over[:1]]
    if part == "raids":  # Too few use up the turn of a raid all the same.
        least = _raids(opponent)["size"][-LEVELS[level]][0]
        few = [each for each in left if each.size < least]
        faults += [("raids size", f"{each.size} at {_clock(each.second)}, at least {least}") for each in few[:1]]
    return faults


def _guards(opponent: Opponent, record: Record) -> Faults:
    stated = opponent.settings.get("guards", 0)
    if opponent.settings.get("attack", {}).get("how") == "skirmish":
        return []  # His script keeps none back.
    if opponent.thing:  # No more can stand there than did at the start.
        stated = min(stated, opponent.beside)
    short = [(minute, home) for minute, home, alive in record.at_home if home < min(stated, alive)]
    seen = ", ".join(f"{home} at {minute} min" for minute, home in short)
    return [("guards", f"{stated} stated, {seen}")] if short else []


def _clock(second: int) -> str:
    return f"{second // 60}:{second % 60:02}"
