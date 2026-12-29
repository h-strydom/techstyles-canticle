"""The test of waves against a closed wall (walled.py): the town is closed in, and the attacker sends waves."""

from pathlib import Path

import pytest

from ror_missions.opponents import script_of
from ror_missions.walled import EAST, NORTH, SOUTH, VARIANTS, WEST, built, made, save


@pytest.mark.parametrize("variant", VARIANTS)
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
