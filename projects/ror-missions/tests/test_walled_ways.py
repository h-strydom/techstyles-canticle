"""The map of ways to strike a closed wall (walled_ways.py): it is played once, so it must at least load."""

from pathlib import Path

import pytest
from test_opponents import has_no_mistake

from ror_missions.walled_ways import CELLS, WAYS, Way, built, save, script_of_way


@pytest.mark.parametrize("way", WAYS, ids=[each.name for each in WAYS])
def test_the_script_of_each_way_has_no_mistake_that_can_be_seen(way: Way) -> None:
    text = script_of_way(way, CELLS[0])
    has_no_mistake(text)
    assert "up-target-" in text


def test_every_way_has_a_player_and_a_wall_of_its_own(tmp_path: Path) -> None:
    scenario = built()
    assert [scenario.player_manager.players[number].tribe_name for number in range(2, 9)] == [w.name for w in WAYS]
    walls = [(int(each.x), int(each.y)) for each in scenario.unit_manager.get_player_units(1) if each.unit_const == 72]
    assert len(walls) == len(set(walls)) == len(WAYS) * 32
    assert save(tmp_path).exists()
