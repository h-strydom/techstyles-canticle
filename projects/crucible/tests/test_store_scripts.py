"""The upgrades of the Glory Store that no single command gives: income, explored ground, and gifts to allies."""

import math
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import POOL, battle

from crucible import explored, income, lore
from crucible.battle import Battle
from crucible.civs.load import shipped
from crucible.field import YOU, Field
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.melee import glory
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.scenario_file import write
from scenarios.library import Scenario

BESIDE = replace(battle(), enemies=(Enemy("Franks", ()), Enemy("Huns", ())), ally="Goths", side=Side.ALLY)


def given(rolled: Rolled, *mastered: str, **levels: int) -> Battle:
    save = Save(upgrades=levels, mastered=mastered)
    return battle_of(rolled, POOL, 7, glory.with_upgrades(Yours(), save))


PLAYED = replace(battle(), enemies=(Enemy("Franks", ()),))  # a civilization of the game, for a scenario


def scripts(found: Battle, folder: Path) -> tuple[str, list[str]]:
    """Write the scenario, and give its script and what its triggers say or remove."""
    told: list[str] = []
    xs: list[str] = []

    def look(scenario: Scenario, _: Field) -> None:
        for trigger in scenario.trigger_manager.triggers:
            told.extend([trigger.name, *(each.message for each in trigger.effects if each.message)])
        xs.extend(each.message for each in scenario.trigger_manager.triggers[0].effects if each.message)

    write(found, folder / "battle.aoe2scenario", also=look)
    return "\n".join(xs), told


@pytest.mark.parametrize(
    ("amounts", "has", "lacks"),
    [
        ({"tithe": 4}, ["cruciblePay(0, centers * 4)", "cruciblePay(3, castles * 4)"], ["cruciblePay(0, castles"]),
        ({"parish": 4}, ["cruciblePay(0, castles * 4)", "cruciblePay(2, centers * 4)"], ["cruciblePay(0, centers"]),
        ({"plunder": 5}, ["(tens - cruciblePlunderedTens) * 5"], ["crucibleTithes"]),
        ({"sack": 25}, ["(razings - cruciblePlunderedRazings) * 25"], ["crucibleTithes"]),
    ],
)
def test_the_script_pays_whole_amounts_for_what_was_bought(
    amounts: dict[str, int], has: list[str], lacks: list[str]
) -> None:
    script = income.script({"tithe": 0, "parish": 0, "plunder": 0, "sack": 0, **amounts})
    assert all(line in script for line in has)
    assert not any(line in script for line in lacks)
    assert script.count("{") == script.count("}")


def test_nothing_bought_pays_nothing() -> None:
    assert income.script(dict.fromkeys(("tithe", "parish", "plunder", "sack"), 0)) == ""


def test_income_and_explored_ground_are_in_the_scenario(tmp_path: Path) -> None:
    found = given(PLAYED, "tithes", tithes=5, plunder=1, known_lands=1)
    script, names = scripts(found, tmp_path)
    assert "rule crucibleTithes" in script
    assert "rule cruciblePlunder" in script
    assert "Crucible: the first look ends" in names


def test_the_ground_is_explored_around_the_first_town_center_alone() -> None:
    start = battle_of(battle(), POOL, 1).field().start(YOU)
    for reach in (6, 12):
        found = explored.spots(start, 120, reach)
        away = [math.dist(each, (start.x, start.y)) for each in found]
        assert max(away) <= explored.TOWN_SIGHT + reach
        assert max(away) + explored.SIGHT >= explored.TOWN_SIGHT + reach - 2
        assert all(0 <= x < 120 and 0 <= y < 120 for x, y in found)


def test_a_gift_to_allies_reaches_them_and_not_you() -> None:
    plain, more = given(BESIDE), given(BESIDE, "diplomat", diplomat=1)
    assert more.players[0] == plain.players[0]
    assert {each.stat for each in more.players[1].effects} >= {"food", "wood", "gold", "stone"}
    assert "start_units" in {each.do for each in more.players[1].effects}
    assert more.players[2:] == plain.players[2:]


def test_shared_lore_draws_team_bonuses_of_others_for_you_and_your_ally(tmp_path: Path) -> None:
    found = given(BESIDE, lore=2)
    drawn = lore.drawn(shipped(), found.players[0].effects, found.seed, found.players[0].civ, "Goths")
    assert len({piece.key for piece, _ in drawn}) == 2
    assert not {piece.civ for piece, _ in drawn} & {"Goths", found.players[0].civ}
    shared = [each for each in found.players[0].effects if each.team]
    assert shared
    made = [command for each in shared for command in commands(shipped(), each)]
    assert all(isinstance(each, Change) and each.shared for each in made)
    _, told = scripts(found, tmp_path)
    assert any(all(piece.civ in line for piece, _ in drawn) for line in told)


def test_shared_lore_gives_nothing_without_an_ally_and_perfect_ones_once_mastered() -> None:
    assert not [each for each in given(battle(), lore=2).players[0].effects if each.team]
    found = given(BESIDE, "lore", lore=1)
    (piece, version), *_ = lore.drawn(shipped(), found.players[0].effects, found.seed, found.players[0].civ, "Goths")
    assert version == "perfect"
    assert piece.versions["perfect"]
