"""The wild boons: what each gives and takes, how two that meet are settled, and when one can be picked."""

import subprocess
from dataclasses import replace
from functools import cache
from importlib.resources import files
from itertools import combinations
from pathlib import Path

import pytest
from melee_battles import battle
from run_rules import RULES
from test_scripts_in_game_language import CHECKER

from crucible.civs.load import load
from crucible.civs.official import ATTRIBUTES
from crucible.field import Field
from crucible.give.able import why_not
from crucible.give.commands import commands
from crucible.give.later import own_units, strangers
from crucible.give.model import Change, Lasting
from crucible.melee import pool
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Chosen, Enemy, Side
from crucible.melee.pool import Modifier
from crucible.melee.yours import Yours
from crucible.run.picks import boons
from crucible.run.wild import leaves_a_way, offerable
from crucible.scenario_file import write
from crucible.scenario_gifts import given
from scenarios.library import opened as opened_scenario

CATALOGUE = load()
POOL = pool.load()
EVERY = {each.id: each for each in boons(RULES)}
WILD = {each.id: each for each in POOL.modifiers if each.wild}
_COSTS = {str(ATTRIBUTES[f"{each}_cost"]) for each in ("food", "wood", "gold", "stone")}


def held_of(*ids: str) -> tuple[Chosen, ...]:
    return tuple(Chosen(each, EVERY[each].name, 1, EVERY[each].points) for each in ids)


@cache
def made_map(civ: str) -> Field:
    """Give the map of the test battle, which no boon changes, so that it is made once."""
    return battle_of(replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()),)), POOL, 5, Yours(civ)).field()


def _you(*ids: str, civ: str = "Britons") -> tuple[list[object], tuple[str, ...]]:
    """Give what the script does for you with these boons, and the names of your effects in their order."""
    rolled = replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()),), boons=held_of(*ids))
    found = battle_of(rolled, POOL, 5, Yours(civ))
    gifts, _ = given(found, made_map(civ))
    return list(gifts[1]), tuple(each.do for each in found.players[0].effects)


def test_each_can_be_given_and_says_what_it_gives_and_takes() -> None:
    assert len(WILD) == 25  # 22 boons, six of them the specialists, without the two rules of the run
    for each in EVERY.values():
        if each.wild:
            assert each.gives, each.id
            assert each.costs, each.id
    assert not {each.id: why_not(CATALOGUE, each.effects) for each in WILD.values() if why_not(CATALOGUE, each.effects)}


def test_what_spoils_what_names_boons_that_there_are() -> None:
    for each in WILD.values():
        assert set(each.spoils) <= set(EVERY), each.id


@pytest.mark.parametrize("pair", list(combinations(sorted(WILD), 2)), ids="+".join)
def test_every_two_can_be_given_together_and_nothing_costs_nothing(pair: tuple[str, str]) -> None:
    given, _ = _you(*pair)
    assert given == _you(*reversed(pair))[0]
    for each in given:
        if isinstance(each, Change) and each.effect == "cMulAttribute" and each.what in _COSTS:
            assert each.value > 0
    moved = {(each.unit, each.how) for each in given if isinstance(each, Lasting)}
    assert not {unit for unit, how in moved if how == "gold"} & {unit for unit, how in moved if how == "no_gold"}


def test_the_order_does_not_follow_the_order_of_the_picks() -> None:
    _, one = _you("giants", "born_ready")
    _, other = _you("born_ready", "giants")
    assert one.index("times") < one.index("add") < one.index("set")
    assert other.index("times") < other.index("add") < other.index("set")


def test_where_all_is_gold_nothing_moves_out_of_it() -> None:
    _, one = _you("mercenaries", "peoples_guard")
    assert "gold_only" in one
    assert "gold_into" not in one
    assert "no_elite" in one


def test_the_script_of_all_of_them_at_once_is_sound(tmp_path: Path) -> None:
    rolled = replace(battle(side=Side.ALONE), enemies=(Enemy("Franks", ()),), boons=held_of(*WILD))
    write(battle_of(rolled, POOL, 5, Yours("Britons")), tmp_path / "battle.aoe2scenario")
    scenario = opened_scenario(tmp_path / "battle.aoe2scenario")
    script = tmp_path / "battle.xs"
    _ = script.write_text("\n".join(e.message for e in scenario.trigger_manager.triggers[0].effects), encoding="utf-8")
    checker = str(files("AoE2ScenarioParser") / CHECKER)
    found = subprocess.run([checker, str(script)], capture_output=True, text=True, check=False)
    assert found.returncode == 0, found.stdout


def test_head_start_prices_the_imperial_age_with_what_the_skipped_ages_cost() -> None:
    given = [c for e in WILD["castle_start"].effects for c in commands(CATALOGUE, e)]
    added = {(each.target, each.what): each.value for each in given if isinstance(each, Change)}
    assert added == {(103, "cAttrAddFoodCost"): 1300, (103, "cAttrAddGoldCost"): 200, (103, "cAttrAddTime"): 290}


def _offered(boon: str, *hand: str, civ: str = "Britons", top: bool = False) -> bool:
    held: list[Modifier] = [EVERY[each] for each in hand]
    return offerable(CATALOGUE, EVERY[boon], held, Yours(civ), at_the_highest=top)


def test_boons_that_spoil_each_other_are_offered_all_the_same() -> None:
    assert _offered("snipers_nest", "siege_party")
    assert _offered("castle_start", "frozen_in_time")
    assert _offered("old_guard", "pilgrims_road")
    assert _offered("peoples_guard", "mercenaries")


def test_a_specialist_is_offered_only_to_who_can_train_one() -> None:
    assert not _offered("elephant_master")
    assert _offered("elephant_master", civ="Khmer")
    assert _offered("camel_master", civ="Saracens")
    assert not _offered("camel_master")


def test_the_two_rules_of_the_run_are_offered_only_where_they_mean_something() -> None:
    assert not _offered("greedy", top=True)
    assert _offered("greedy")
    assert not _offered("trade_in")
    assert _offered("trade_in", "giants")


def test_no_boons_in_hand_together_take_every_soldier() -> None:
    assert leaves_a_way(CATALOGUE, [e for each in EVERY.values() for e in each.effects])


def test_stranger_oath_draws_another_unit_for_another_battle() -> None:
    drawn: set[tuple[str, ...]] = set()
    for seed in range(8):
        rolled = replace(battle(side=Side.ALONE), seed=seed, boons=held_of("strangers_oath"))
        effects = battle_of(rolled, POOL, 5, Yours("Britons")).players[0].effects
        drawn.add(next(each.on for each in effects if each.do == "elite"))
        assert "Longbowman" in next(each.on for each in effects if each.do == "keep_off")
    assert len(drawn) > 1


def test_only_the_castle_unit_of_a_civilization_is_meant_and_drawn() -> None:
    assert own_units(CATALOGUE, "Lithuanians") == ("Leitis", "Elite Leitis")
    drawn = {plain for plain, _ in strangers(CATALOGUE, "Britons")}
    assert "Cataphract" in drawn
    assert not drawn & {"Turtle Ship", "Caravel", "Genitour", "Bolas Rider"}
