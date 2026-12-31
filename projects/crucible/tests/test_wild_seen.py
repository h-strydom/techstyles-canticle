"""The one match that shows the wild boons: who gets what, what a good report proves and that its script is sound."""

import subprocess
from importlib.resources import files
from pathlib import Path

from seen_reports import CATALOGUE, POOL
from test_melee_seen_record import file_of, places_in
from test_scripts_in_game_language import CHECKER

from crucible.bench.expected import applied
from crucible.bench.judge import PROVEN, WRONG
from crucible.bench.measures import ALL_TO_GOLD, TAKES_GOLD, Key, Measure
from crucible.bench.result import Values
from crucible.civs.official import ATTRIBUTES
from crucible.give.later import own_units
from crucible.melee import pool as pools
from crucible.melee.seen.__main__ import main
from crucible.melee.seen.judge import judge, uncaught
from crucible.melee.seen.plan import AFTER, AT_ONCE, BEFORE, Plan, effects_for, measured, starts_later, wild_plan
from crucible.melee.seen.record import record, unbacked
from scenarios.library import opened

FOUND = wild_plan(CATALOGUE, POOL, "canticle-melee-wild", mark=4403)
WILD = {each.id for each in POOL.modifiers if each.wild}
_FOOD, _WOOD, _GOLD, _STONE = (ATTRIBUTES[f"{each}_cost"] for each in ("food", "wood", "gold", "stone"))


def _expected(found: Plan) -> dict[tuple[int, Key], list[Measure]]:
    modifiers = {each.id: each for each in POOL.modifiers}
    all_of_them: dict[tuple[int, Key], list[Measure]] = {}
    for each in found.given:
        if not each.withheld:
            effects = effects_for(CATALOGUE, found, each.player, modifiers[each.id].effects)
            for measure in measured(CATALOGUE, effects, 1):
                all_of_them.setdefault((each.player, measure.key), []).append(measure)
    return all_of_them


# What a Castle Age player of a match has from the start, with no research. Anything else reads 0 before.
_THERE = ("Town Center", "Watch Tower", "Stone Wall", "Castle", "Archery Range", "Stable", "Blacksmith")
_HAD = (*_THERE, "Knight", "Archer")


def _had(player: int) -> set[int]:
    own = [name for name in own_units(CATALOGUE, FOUND.civs[player - 1]) if not name.startswith("Elite ")]
    return {number for name in (*_HAD, *own) for number in CATALOGUE.things[name]}


def _age(player: int) -> float:
    """Give the age that the game reads before the script gives anything: the scenario has set it already."""
    return 2.0 if starts_later(POOL, FOUND, player) else 0.0


def numbers(found: Plan) -> Values:
    """Give what the game would write, and each change as the game makes it."""
    wanted = _expected(found)
    values: Values = {}
    for number, line in enumerate(found.lines):
        key = line.key
        before = {"resource": 1.0, "count": 0.0, "tech_off": 0.0}.get(key.kind, 100.0)
        given = wanted.get((line.player, key), [])
        ops = {each.op for each in given}
        if key.kind == "available":
            before = float(key.number in _had(line.player))
        if key.kind == "age":
            before = _age(line.player)
            after = before
        elif key.kind == "attribute" and key.number in CATALOGUE.lacks.get(f"{key.attribute}:{key.damage_class}", []):
            after = before
        elif ALL_TO_GOLD in ops:
            after = 400.0
        elif TAKES_GOLD in ops:
            after = 200.0 if key.attribute == _FOOD else 100.0
        else:
            after = applied(key, before, given, max((each.age for each in given), default=0))
        values |= {(number, BEFORE): before, (number, AT_ONCE): after, (number, AFTER): after}
    return values


def test_each_wild_boon_is_given_once_and_one_of_them_is_the_trap() -> None:
    given = [each.id for each in FOUND.given if not each.withheld]
    assert sorted(given) == sorted(WILD)
    assert sum(each.withheld for each in FOUND.given) == 1
    assert (FOUND.kind, len(FOUND.civs)) == ("boons", 8)


def test_a_good_report_proves_every_wild_boon_and_the_trap_says_no() -> None:
    report = judge(CATALOGUE, POOL, FOUND, numbers(FOUND))
    assert not {g.id: v.why for g, v in report.numbers.items() if v.what != PROVEN and not g.withheld}
    assert [v.what for g, v in report.numbers.items() if g.withheld] == [WRONG]
    assert uncaught(report) == []


def test_a_boon_that_did_nothing_is_not_proven() -> None:
    values = numbers(FOUND)
    nothing = {key: values[key[0], BEFORE] for key in values}
    report = judge(CATALOGUE, POOL, FOUND, nothing)
    assert not [each.id for each, verdict in report.numbers.items() if verdict.what == PROVEN]


def test_its_proofs_fill_the_pool(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    file = file_of(tmp_path / "wild.xsdat", numbers(FOUND), FOUND.mark)
    _ = record(CATALOGUE, POOL, FOUND, file, places)
    offered = pools.offered(pools.load(places.pool), tmp_path)
    assert {each.id for each in offered.modifiers} >= WILD
    assert unbacked(CATALOGUE, pools.load(places.pool), tmp_path) == []


def test_the_match_is_written_and_its_script_is_sound(tmp_path: Path) -> None:
    assert main(["make", "--wild", "--out", str(tmp_path)]) == 0
    scenario = opened(tmp_path / "canticle-melee-wild.aoe2scenario")
    script = tmp_path / "wild.xs"
    _ = script.write_text("\n".join(e.message for e in scenario.trigger_manager.triggers[0].effects), encoding="utf-8")
    checker = str(files("AoE2ScenarioParser") / CHECKER)
    found = subprocess.run([checker, str(script)], capture_output=True, text=True, check=False)
    assert found.returncode == 0, found.stdout
    print("lines", len(script.read_text(encoding="utf-8").splitlines()))
