"""Made-up reports of a test match of the Grand Melee: what the game would write when all is well."""

from crucible.bench.expected import applied
from crucible.bench.measures import Key, Measure
from crucible.bench.result import Values
from crucible.civs.load import load
from crucible.melee import pool as pools
from crucible.melee.seen.plan import (
    AFTER,
    ALL_GONE,
    AT_ONCE,
    BEFORE,
    END,
    FIRST,
    FIRST_GONE,
    KING_KILLED,
    KINGS_GONE,
    LATER,
    MINUTE,
    PLAY,
    TOWN_RAZED,
    YOU,
    Plan,
    measured,
    plan,
)

CATALOGUE = load()
POOL = pools.load()
MATCH = plan(CATALOGUE, POOL, FIRST[0], "canticle-melee-1", 4403)


def _before(key: Key) -> float:
    return 0.0 if key.kind in ("resource", "count") else 100.0


def numbers(found: Plan = MATCH) -> Values:
    """Give what is read before and after the modifiers, with the trap not given."""
    modifiers = {each.id: each for each in POOL.modifiers}
    expected: dict[tuple[int, Key], list[Measure]] = {}
    for each in found.given:
        if not each.withheld:
            for measure in measured(CATALOGUE, modifiers[each.id].effects, each.level):
                expected.setdefault((each.player, measure.key), []).append(measure)
    values: Values = {}
    for number, line in enumerate(found.lines):
        before = _before(line.key)
        lacks = CATALOGUE.lacks.get(f"{line.key.attribute}:{line.key.damage_class}", [])
        if line.key.kind == "attribute" and line.key.number in lacks:
            after = before
        else:
            after = applied(line.key, before, expected.get((line.player, line.key), []), 0)
        values |= {(number, BEFORE): before, (number, AT_ONCE): after, (number, AFTER): after}
    return values


def _doing(player: int, minute: int) -> dict[str, float]:
    if player == YOU:
        return {"villagers": 3, "buildings": 1}
    return {"age": min(minute // 8, 2), "villagers": 2 * minute, "soldiers": minute, "kills": minute // 3}


def _at_end(player: int, what: str, stage: int, doing: float) -> float:
    """Give what stands after the Kings fell, after the first Town Center of two fell, and after all did."""
    razed = player in TOWN_RAZED
    lost = player in KING_KILLED or (razed and stage == ALL_GONE)
    if what == "out":
        return 1 if lost else 0
    if what == "buildings":
        return 0 if lost else 9
    if what == "tc109" and razed:  # a second one was made for him, then the first one fell
        return {KINGS_GONE: 2, FIRST_GONE: 1, ALL_GONE: 0}[stage]
    return 0 if lost and (what.startswith("tc") or what in ("villagers", "soldiers")) else doing


def playing(found: Plan = MATCH) -> Values:
    """Give the minutes and the end: the computer players do well, you do nothing, and the goals put out."""
    values: Values = {(found.difficulty_line(), BEFORE): 1}  # Hard
    for player in range(1, 9):
        for what in PLAY:
            line = found.play_line(player, what)
            for minute in range(1, END + 1):
                usual = {"buildings": 9, "tc109": 1}.get(what, 0)
                values[line, MINUTE + minute] = _doing(player, minute).get(what, usual)
            for stage in (KINGS_GONE, FIRST_GONE, ALL_GONE):
                values[line, stage] = _at_end(player, what, stage, values[line, MINUTE + END])
            values[line, LATER] = values[line, ALL_GONE]
    return values


def good(found: Plan = MATCH) -> Values:
    """Give a whole report in which everything passes and both traps say no."""
    return numbers(found) | playing(found)
