"""What the review of the wild boons found: the match that shows them reads what a game would give, and the rest."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import battle
from run_rules import RULES, due, only
from seen_reports import CATALOGUE, POOL
from test_wild_boons import EVERY, held_of, made_map
from test_wild_seen import FOUND, numbers

from crucible.bench.judge import NOT_MEASURABLE, PROVEN
from crucible.bench.measures import AGE, AVAILABLE
from crucible.civs.official import PLAYER_RESOURCES
from crucible.give.commands import Change, Command, Lasting
from crucible.give.later import concrete, strangers
from crucible.maps.make import NoMapError
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.seen.__main__ import main
from crucible.melee.seen.judge import judge
from crucible.melee.yours import Yours
from crucible.run import crown, progress
from crucible.run.picks import offerable_now
from crucible.saves import transfer
from crucible.scenario_gifts import given
from scenarios.library import opened


def _verdicts(values: dict[tuple[int, int], float]) -> dict[str, str]:
    report = judge(CATALOGUE, POOL, FOUND, values)
    return {given.id: verdict.what for given, verdict in report.numbers.items() if not given.withheld}


def test_head_start_is_proven_against_a_seat_that_starts_in_the_dark_age() -> None:
    values = numbers(FOUND)
    ages = sorted(values[n, 0] for n, line in enumerate(FOUND.lines) if line.key.kind == AGE)
    assert ages == [0.0, 2.0]  # the game reads the Castle Age before the script gives anything
    assert _verdicts(values)["castle_start"] == PROVEN


def test_head_start_is_not_proven_where_its_seat_reads_the_dark_age() -> None:
    values = numbers(FOUND)
    for n, line in enumerate(FOUND.lines):
        if line.key.kind == AGE:
            values |= {(n, stage): 0.0 for stage in (0, 1, 2)}
    assert _verdicts(values)["castle_start"] != PROVEN


def test_what_is_switched_off_is_read_on_things_that_a_player_has_before() -> None:
    values = numbers(FOUND)
    verdicts = _verdicts(values)
    for each in ("living_fortress", "open_gates", "boots_only", "born_ready", "one_heart", "pilgrims_road"):
        assert verdicts[each] == PROVEN, each
    for n, line in enumerate(FOUND.lines):
        if line.key.kind == AVAILABLE and values[n, 1] == 0:
            assert values[n, 0] == 1, line


def test_a_thing_that_was_not_there_before_is_a_fault_of_the_match() -> None:
    values = numbers(FOUND)
    n = next(n for n, line in enumerate(FOUND.lines) if line.key.kind == AVAILABLE and values[n, 1] == 0)
    values |= {(n, 0): 0.0}
    report = judge(CATALOGUE, POOL, FOUND, values)
    faults = [v for v in report.numbers.values() if "a fault of the match" in v.why]
    assert [v.what for v in faults] == [NOT_MEASURABLE]


def test_the_seat_of_boots_only_gets_a_barracks(tmp_path: Path) -> None:
    assert main(["make", "--wild", "--out", str(tmp_path)]) == 0
    scenario = opened(tmp_path / "canticle-melee-wild.aoe2scenario")
    seat = next(given.player for given in FOUND.given if given.id == "boots_only")
    barracks = 12
    assert barracks in {unit.unit_const for unit in scenario.unit_manager.units[seat]}


def _you(*ids: str, mine: Yours | None = None) -> list[Command]:
    rolled = replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()),), boons=held_of(*ids))
    mine = mine or Yours("Britons")
    return given(battle_of(rolled, POOL, 5, mine), made_map(mine.civ))[0][1]


def _ages(given: list[Command]) -> list[str]:
    return [
        each.what for each in given if isinstance(each, Change) and each.effect == "cModifyTech" and each.target == 103
    ]


def test_a_discount_on_the_ages_reaches_the_price_of_head_start() -> None:
    said = _ages(_you("castle_start", "cheap_ages"))
    assert said.index("cAttrAddFoodCost") < said.index("cAttrMulFoodCost")


def test_and_a_discount_that_is_yours_reaches_it_too() -> None:
    cheaper = tuple(Change(0, "cModifyTech", 103, "cAttrMulFoodCost", 0.5) for _ in range(1))
    said = _ages(_you("castle_start", mine=Yours("Britons", commands=cheaper)))
    assert said.index("cAttrAddFoodCost") < said.index("cAttrMulFoodCost")


def test_stranger_oath_never_draws_the_unit_that_stands_in_your_slot() -> None:
    plain, elite = strangers(CATALOGUE, "Britons")[0]
    oath = EVERY["strangers_oath"].effects
    for seed in range(200):
        drawn = concrete(CATALOGUE, oath, "Britons", (plain, elite), seed)
        assert (elite,) not in [each.on for each in drawn if each.do == "elite"], seed


def test_all_in_counts_the_step_of_greedy() -> None:
    save = progress.open_run(due(), RULES, 1)
    save = progress.set_difficulty(save, DIFFICULTIES[-2])
    assert save.run
    greedy = replace(save.run, picks=held_of("greedy"), upgrades={"all_in": 1})
    with pytest.raises(ValueError, match="Nothing is one step higher"):
        _ = crown.all_in(replace(save, run=greedy), RULES, 0)


def test_greedy_is_not_in_the_pick_after_the_fourth_win() -> None:
    save = progress.open_run(due(), RULES, 1)
    assert save.run
    offered = {stage: {e.id for e in offerable_now(RULES, replace(save.run, stage=stage), Yours())} for stage in (3, 4)}
    assert "greedy" in offered[3]
    assert "greedy" not in offered[4]


def test_a_run_says_which_battle_was_rolled_anew() -> None:
    rules = only("horde")
    save = progress.open_run(due(), rules, 1)
    assert save.run
    old = save.run.battles[0].seed

    def fails(found: Rolled, _pool: Pool, _mine: Yours) -> None:
        if found.seed == old:
            raise NoMapError("made up")

    after = progress.make_sure(save, replace(rules, build=fails)).run
    assert after
    assert after.redone == (0,)
    assert transfer.taken(transfer.export(replace(save, run=after)))[0].run == after
    kept = progress.make_sure(save, rules).run
    assert kept
    assert kept.redone == ()


def test_the_market_fee_of_merchant_prince_is_set_again_and_again() -> None:
    fee = PLAYER_RESOURCES["market_fee"]
    assert Lasting(0, fee, "nothing") in _you("merchant_prince")
