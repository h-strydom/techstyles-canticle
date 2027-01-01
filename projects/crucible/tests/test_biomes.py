"""Biomes change the look of a map and nothing else."""

import pytest
from feature_maps import of

from crucible import scenario_file
from crucible.field import Field
from crucible.maps.biomes import BIOMES
from scenarios.library import Scenario, blank

OTHER = [name for name in BIOMES if name != "meadow"]


def _written(field: Field) -> Scenario:
    scenario = blank()
    scenario.map_manager.map_size = field.size
    scenario_file.ground_of(scenario, field)
    _ = scenario_file.objects(scenario, field)
    return scenario


def _grounds(scenario: Scenario) -> set[int]:
    return {tile.terrain_id for tile in scenario.map_manager.terrain}


def _wild(scenario: Scenario) -> set[int]:
    return {unit.unit_const for unit in scenario.unit_manager.units[0]}


def test_there_are_six_and_none_is_snowy() -> None:
    assert len(BIOMES) == 6
    assert not [name for name, biome in BIOMES.items() if "snow" in (name + biome.words).lower()]


@pytest.mark.parametrize("biome", OTHER)
def test_a_biome_moves_nothing(biome: str) -> None:
    plain, found = of("arabia-2"), of("arabia-2", biome=biome)
    assert (found.things, found.ground, found.heights) == (plain.things, plain.ground, plain.heights)


@pytest.mark.parametrize("biome", OTHER)
def test_a_biome_shows_other_ground_and_other_wild_things_in_the_game(biome: str) -> None:
    plain, found = _written(of("arabia-2")), _written(of("arabia-2", biome=biome))
    assert _grounds(found) != _grounds(plain)
    assert _wild(found) != _wild(plain)
