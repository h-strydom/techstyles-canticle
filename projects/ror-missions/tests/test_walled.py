"""The test of waves against a closed wall (walled.py): the town is closed in, and the attacker sends waves."""

import re
from pathlib import Path
from typing import cast

import pytest
from test_opponents import has_no_mistake

from ror_missions.opponents import script_of
from ror_missions.settings import rome_id
from ror_missions.walled import EAST, NORTH, SOUTH, VARIANTS, WEST, built, made, save


@pytest.mark.parametrize("variant", [each for each in VARIANTS if each not in {"gap", "beside"}])
def test_the_wall_is_closed_and_towers_stand_behind_it(variant: str) -> None:
    town = made(variant)[0].players[0]
    taken = {(int(each.x), int(each.y)) for each in town.objects}
    ring = [(x, y) for x in range(WEST, EAST + 1) for y in range(NORTH, SOUTH + 1)]
    assert all(tile in taken for tile in ring if tile[0] in (WEST, EAST) or tile[1] in (NORTH, SOUTH))
    inside = [tile for tile in taken if WEST < tile[0] < EAST and NORTH < tile[1] < SOUTH]
    assert len(inside) > 30


@pytest.mark.parametrize("variant", VARIANTS)
def test_it_is_built_and_saved_with_a_script_that_sends_waves(variant: str, tmp_path: Path) -> None:
    scenario = built(variant)
    assert len(scenario.unit_manager.get_player_units(2)) > 30
    assert len(save(tmp_path)) == len(VARIANTS)


@pytest.mark.parametrize("variant", VARIANTS)
def test_his_script_sends_waves(variant: str) -> None:
    original, his = made(variant)
    assert "(up-create-group 0 0 c: wave)" in script_of(original, "walled-town", 2, his)


def test_one_match_has_a_way_through_the_wall() -> None:
    town = made("gap")[0].players[0]
    taken = {(int(each.x), int(each.y)) for each in town.objects}
    assert [x for x in range(WEST, EAST + 1) if (x, NORTH) not in taken]


@pytest.mark.parametrize("variant", ["hoplites", "gap", "beside"])
def test_without_siege_weapons_he_breaks_the_wall_by_hand(variant: str) -> None:
    original, his = made(variant)
    text = script_of(original, "walled-town", 2, his)
    assert "gl-breach-has" in text
    assert f"(train {rome_id('Stone Thrower')})" not in text
    assert all(f"(train {rome_id(kind)})" in text for kind in ("Hoplite", "Bowman"))


def test_the_test_map_alone_reports_its_breach_in_the_chat() -> None:
    said = str(built("hoplites").player_manager.players[2].ai_script)
    has_no_mistake(said)
    assert "up-chat-data-to-all" in said
    original, his = made("hoplites")
    assert "up-chat-data-to-all" not in script_of(original, "walled-town", 2, his)


def test_the_report_in_the_chat_has_goals_of_its_own() -> None:
    said = str(built("hoplites").player_manager.players[2].ai_script)
    numbers = dict(cast("list[tuple[str, str]]", re.findall(r"\(defconst (gl-[\w-]+) (\d+)\)", said)))
    mine = {name: value for name, value in numbers.items() if name in {"gl-report-hp", "gl-report-told"}}
    assert len(mine) == 2
    for name, value in mine.items():
        assert [each for each, other in numbers.items() if other == value] == [name]
