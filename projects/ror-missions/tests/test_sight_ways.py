"""The map of ways to an ally who shows you nothing (sight_ways.py): it is played once, so it must at least load."""

from itertools import pairwise
from pathlib import Path

from ror_missions.sight_ways import WAYS, built, save
from scenarios.library import opened


def test_every_way_has_a_player_of_its_name_with_a_house_and_his_stances(tmp_path: Path) -> None:
    scenario = opened(save(tmp_path))
    for number, way in enumerate(WAYS, start=2):
        player = scenario.player_manager.players[number]
        assert player.tribe_name == way.name
        assert any(each.unit_const == 70 for each in scenario.unit_manager.get_player_units(number))
        assert player.diplomacy is not None
        assert (scenario.player_manager.players[1].diplomacy or [])[number - 1] == way.yours
        assert player.diplomacy[0] == way.his


def test_nothing_of_one_row_stands_near_another() -> None:
    scenario = built()
    rows = {int(unit.y) for number in range(2, 9) for unit in scenario.unit_manager.get_player_units(number)}
    heights = sorted(rows)
    assert all(b - a <= 6 or b - a >= 12 for a, b in pairwise(heights))
