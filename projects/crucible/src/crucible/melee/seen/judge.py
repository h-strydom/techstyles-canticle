"""Says by the rules of play, and by the numbers, what one match showed."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace

from crucible.bench.expected import COSTS, applied, whole
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG, tolerance
from crucible.bench.measures import AGE, ALL_TO_GOLD, ATTRIBUTE, RESOURCE, TAKES_GOLD, Key, Measure
from crucible.bench.result import Values
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.offer import digest
from crucible.melee.pool import Pool
from crucible.melee.seen.plan import (
    AFTER,
    ALIVE_AT,
    ALL_GONE,
    AT_ONCE,
    BEFORE,
    CASTLE_AGE,
    CASTLE_BY,
    END,
    FIRST_GONE,
    FOUGHT,
    HARD,
    KING_KILLED,
    KINGS_GONE,
    LATER,
    MINUTE,
    SOLDIERS,
    TOWN_CENTERS,
    TOWN_RAZED,
    VILLAGERS,
    YOU,
    Given,
    Plan,
    effects_for,
    measured,
    starts_later,
)

_SPARED = (4, 7, 8)  # whom neither end touches


@dataclass(frozen=True)
class Verdict:
    """What a match showed about one thing."""

    what: str  # PROVEN, WRONG or NOT_MEASURABLE
    why: str = ""


@dataclass(frozen=True)
class Report:
    """What one match showed: how each player played, each modifier of each player, and the two goals."""

    play: Mapping[int, Verdict]
    numbers: Mapping[Given, Verdict]
    goals: Mapping[str, Verdict]
    hard: bool  # whether the game says that the match was played on Hard


def _play(plan: Plan, values: Values, player: int) -> Verdict:
    def read(what: str, minute: int) -> float:
        return values[plan.play_line(player, what), MINUTE + minute]

    try:
        ages = [read("age", minute) for minute in range(1, CASTLE_BY + 1)]
        civilians = [read("villagers", minute) for minute in range(1, END + 1)]
        soldiers = [read("soldiers", minute) for minute in range(1, END + 1)]
        fought = max(read("kills", minute) + read("razings", minute) for minute in range(1, END + 1))
        out = read("out", ALIVE_AT)
    except KeyError:
        return Verdict(NOT_MEASURABLE, f"the match was not read up to minute {END}")
    failed = [
        said
        for passed, said in (
            (max(ages) >= CASTLE_AGE, f"no Castle Age by minute {CASTLE_BY}"),
            (max(civilians) >= VILLAGERS, f"at most {max(civilians):.0f} civilians, not {VILLAGERS}"),
            (max(soldiers) >= SOLDIERS, f"at most {max(soldiers):.0f} soldiers, not {SOLDIERS}"),
            (fought >= FOUGHT, f"killed and razed {fought:.0f}, not {FOUGHT}"),
            (out == 0, f"out before minute {ALIVE_AT}"),
        )
        if not passed
    ]
    return Verdict(WRONG, "; ".join(failed)) if failed else Verdict(PROVEN)


def _expected(key: Key, before: float, given: list[Measure], lacking: frozenset[Key]) -> float:
    # What a unit does not have, the game does not add to: no price is below nought, and some units lack a class.
    if key in lacking or (key.kind == ATTRIBUTE and key.attribute in COSTS and before < 0):
        return before
    return applied(key, before, given, 0)


def _near(key: Key, expected: float, got: float, of_this: list[Measure]) -> bool:
    """Say whether a reading is what was expected. `of_this` are the measures of this number."""
    if key.kind == RESOURCE:  # The computer player may spend between two readings.
        slack = min(100.0, max((each.value for each in of_this), default=0.0) / 4)
        return expected - slack <= got <= expected + tolerance(key, expected)
    # A civilization bonus or a second multiplication may round on its own, which is not seen: one unit is left open.
    return abs(got - expected) <= (1.0 if whole(key) else tolerance(key, expected))


@dataclass(frozen=True)
class _Player:
    """The numbers of one player, and all that was expected to change them."""

    values: Values
    at: Mapping[Key, int]
    given: Mapping[Key, list[Measure]]  # All that is expected to change each number, in its order.
    lacking: frozenset[Key]  # Attacks and armours of classes that their unit does not have.
    off: frozenset[Key] = frozenset()  # what is expected to be switched off
    age: float | None = None  # what the age reads where nothing has set it, if the match reads that

    def before(self, key: Key) -> float:
        """Give what a number would be without any modifier.

        A match sets the age of who starts later in the scenario, so his own reading before already has it.
        """
        return self.age if key.kind == AGE and self.age is not None else self.values[self.at[key], BEFORE]

    def expected(self, key: Key, given: list[Measure]) -> float:
        """Give what a reading has to be. A cost that moves depends on the other costs of its unit."""
        before = self.before(key)
        moves = [each.op for each in given if each.op in (ALL_TO_GOLD, TAKES_GOLD)]
        if not moves:
            return _expected(key, before, given, self.lacking)
        costs = {
            attribute: max(0.0, self.values[self.at[other], BEFORE])
            if (other := replace(key, attribute=attribute)) in self.at
            else 0.0
            for attribute in COSTS
        }
        food, wood, gold, stone = COSTS
        if moves[0] == ALL_TO_GOLD:
            return sum(costs.values())
        into = max((food, wood, stone), key=lambda each: costs[each])
        return before + costs[gold] if key.attribute == into else before

    def compare(self, key: Key) -> tuple[str, str]:
        number = self.at[key]
        before = self.values.get((number, BEFORE))
        later = [self.values.get((number, stage)) for stage in (AT_ONCE, AFTER)]
        got = [each for each in later if each is not None]
        if before is None or not got:
            return NOT_MEASURABLE, f"{key.kind} {key.number}: no reading"
        of_this = self.given.get(key, [])
        if key in self.off and before == 0:  # it would read the same with the Boon doing nothing
            return NOT_MEASURABLE, f"{key.kind} {key.number} was not there before: a fault of the match"
        expected = self.expected(key, of_this)
        if any(_near(key, expected, each, of_this) for each in got):
            return PROVEN, ""
        said = f"{key.kind} {key.number}/{key.attribute}: expected {expected:g}, measured {got[-1]:g}"
        return WRONG, said

    def shows(self, key: Key, effect: set[Measure]) -> bool:
        """Say whether this reading would be another one without the effect."""
        of_this = self.given.get(key, [])
        without = [each for each in of_this if each not in effect]
        if key in self.lacking:
            return False
        return not _near(key, self.expected(key, of_this), self.expected(key, without), of_this)


def _modifier(catalogue: Catalogue, effects: tuple[Effect, ...], given: Given, player: _Player) -> Verdict:
    mine = {each.key for each in measured(catalogue, effects, given.level)}
    keys = [key for key in player.at if key in mine]
    found = [player.compare(key) for key in keys]
    for what in (WRONG, NOT_MEASURABLE):
        if said := [why for each, why in found if each == what]:
            return Verdict(what, "; ".join(said[:3]))
    for effect in effects:
        if effect.do == "relics_at_home":
            continue  # they stand in the scenario, so no number of the script shows them
        changes = set(measured(catalogue, (effect,), given.level))
        changed = {each.key for each in changes}
        if not any(player.shows(key, changes) for key in keys if key in changed):
            return Verdict(NOT_MEASURABLE, f"{effect.do} {effect.stat} changes nothing that was read")
    return Verdict(PROVEN)


def _numbers(catalogue: Catalogue, pool: Pool, plan: Plan, values: Values) -> dict[Given, Verdict]:
    modifiers = {each.id: each for each in pool.modifiers}
    known = {
        g: modifiers[g.id] for g in plan.given if g.id in modifiers and digest(modifiers[g.id].effects) == g.effects
    }
    written = {g: effects_for(catalogue, plan, g.player, modifier.effects) for g, modifier in known.items()}
    players: dict[int, _Player] = {}
    age = next(
        (
            values.get((number, BEFORE))
            for number, line in enumerate(plan.lines)
            if line.key.kind == AGE and not starts_later(pool, plan, line.player)
        ),
        None,
    )
    for player in {each.player for each in plan.given}:
        at = {line.key: number for number, line in enumerate(plan.lines) if line.player == player}
        # The trap is in what is expected, though it is not given.
        all_of_his: dict[Key, list[Measure]] = {}
        for each, effects in written.items():
            if each.player == player:
                for measure in measured(catalogue, effects, each.level):
                    all_of_his.setdefault(measure.key, []).append(measure)
        lacking = frozenset(
            key
            for key in all_of_his
            if key.kind == ATTRIBUTE and key.number in catalogue.lacks.get(f"{key.attribute}:{key.damage_class}", [])
        )
        off = frozenset(
            measure.key
            for each, effects in written.items()
            if each.player == player
            for effect in effects
            if effect.do == "keep_off"
            for measure in measured(catalogue, (effect,), each.level)
        )
        players[player] = _Player(values, at, all_of_his, lacking, off, age)
    return {
        each: _modifier(catalogue, written[each], each, players[each.player])
        if each in written
        else Verdict(NOT_MEASURABLE, "the modifier changed after the match was made")
        for each in plan.given
    }


@dataclass(frozen=True)
class _End:
    """What stood of each player at the end of a match."""

    plan: Plan
    values: Values

    def read(self, player: int, what: str, stage: int) -> float:
        return self.values[self.plan.play_line(player, what), stage]

    def out(self, player: int, stage: int) -> bool:
        return self.read(player, "out", stage) > 0

    def beaten(self, player: int, stage: int) -> bool:
        """Say whether he is out and has no Villager, soldier or Town Center."""
        kept = ("villagers", "soldiers", *(f"tc{number}" for number in TOWN_CENTERS))
        return self.out(player, stage) and not any(self.read(player, what, stage) for what in kept)

    def gone(self, player: int, stage: int) -> bool:
        """Say whether nothing of him is left, buildings too.

        Seen: 15 seconds after an end the game counted one building more for him, and 20 seconds later none. So this
        is asked of the readings after the one that shows him beaten.
        """
        return self.beaten(player, stage) and self.read(player, "buildings", stage) == 0

    def read_later(self) -> bool:
        return (self.plan.play_line(YOU, "out"), LATER) in self.values

    def alive(self, players: tuple[int, ...]) -> list[int]:
        return [player for player in players if not self.out(player, MINUTE + END)]

    def got_another(self, player: int) -> bool:
        """Say whether a further Town Center came. A count going up shows it, however the game counts the forms."""
        return any(
            self.read(player, f"tc{number}", KINGS_GONE) > self.read(player, f"tc{number}", MINUTE + END)
            for number in TOWN_CENTERS
        )


def _verdict(missed: list[str], lost: int, kept: int, unread: str = "") -> Verdict:
    if missed:
        return Verdict(WRONG, "; ".join(missed))
    if unread:
        return Verdict(NOT_MEASURABLE, unread)
    if not lost or not kept:
        return Verdict(NOT_MEASURABLE, "nobody was left to take it from, or nobody to spare")
    return Verdict(PROVEN)


def _king(end: _End) -> Verdict:
    lost = end.alive(KING_KILLED)
    kept = end.alive((*_SPARED, *TOWN_RAZED))
    after = (FIRST_GONE, ALL_GONE, *((LATER,) if end.read_later() else ()))
    missed = [f"player {p} was not put out" for p in lost if not end.beaten(p, KINGS_GONE)]
    missed += [f"player {p} kept something or came back" for p in lost if not all(end.gone(p, s) for s in after)]
    missed += [f"player {p} was put out without cause" for p in kept if end.out(p, KINGS_GONE)]
    return _verdict(missed, len(lost), len(kept))


def _raze(end: _End) -> Verdict:
    """Judge raze by those who got a second Town Center: in after the first fell, out after all did."""
    lost = [p for p in end.alive(TOWN_RAZED) if not end.out(p, KINGS_GONE) and end.got_another(p)]
    kept = end.alive(_SPARED)
    missed = [f"player {p} was out when only his first Town Center fell" for p in lost if end.out(p, FIRST_GONE)]
    missed += [f"player {p} was not put out" for p in lost if not end.beaten(p, ALL_GONE)]
    missed += [f"player {p} was put out without cause" for p in kept if end.out(p, ALL_GONE)]
    unread = ""
    if end.read_later():
        missed += [f"player {p} kept something or came back" for p in lost if not end.gone(p, LATER)]
    elif any(end.read(p, "buildings", ALL_GONE) for p in lost):
        unread = "a building was still counted at the last reading, and nothing was read after it"
    return _verdict(missed, len(lost), len(kept), unread)


def _goal(plan: Plan, values: Values, judged: Callable[[_End], Verdict]) -> Verdict:
    try:
        return judged(_End(plan, values))
    except KeyError:
        return Verdict(NOT_MEASURABLE, "the end of the match was not read")


def judge(catalogue: Catalogue, pool: Pool, plan: Plan, values: Values) -> Report:
    """Judge one report. A match of Boons has no play and no goals."""
    if plan.kind == "boons":
        return Report({}, _numbers(catalogue, pool, plan, values), {}, hard=True)
    play = {player: _play(plan, values, player) for player in range(1, len(plan.civs) + 1)}
    goals = {"king": _goal(plan, values, _king), "raze": _goal(plan, values, _raze)}
    hard = values.get((plan.difficulty_line(), BEFORE)) == HARD
    return Report(play, _numbers(catalogue, pool, plan, values), goals, hard)


def uncaught(report: Report) -> list[str]:
    """Name why nothing of a match can be believed: a trap that did not say no, or another difficulty."""
    found = [
        f"{each.id} was not given to player {each.player} and is {verdict.what}"
        for each, verdict in report.numbers.items()
        if each.withheld and verdict.what != WRONG
    ]
    if not report.hard:
        found.append("the game does not say that the match was played on Hard")
    if YOU in report.play and report.play[YOU].what != WRONG:
        found.append(f"you did nothing, and the rules of play say {report.play[YOU].what}")
    return found
