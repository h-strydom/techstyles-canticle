"""The numbers of the game for the grounds, trees and animals of each biome (`maps/biomes.py`)."""

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.terrains import TerrainId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.field import Ground, Kind
from crucible.scenario_objects import OBJECTS, TERRAINS

# Grass, lush grass, dry grass, dirt, earth, forest floor.
_LAND = (Ground.GRASS, Ground.GRASS_LUSH, Ground.GRASS_DRY, Ground.DIRT, Ground.EARTH, Ground.FOREST)


def _look(
    grounds: tuple[int, ...], tree: int, animals: tuple[int, int, int]
) -> tuple[dict[Ground, int], dict[Kind, int]]:
    things: dict[Kind, int] = dict(zip((Kind.TREE, Kind.SHEEP, Kind.DEER, Kind.BOAR), (tree, *animals), strict=True))
    return dict(zip(_LAND, grounds, strict=True)), things


_LOOKS = {
    "mediterranean": _look(
        (
            TerrainId.GRASS_3,
            TerrainId.GRASS_2,
            TerrainId.GRASS_DRY,
            TerrainId.DIRT_1,
            TerrainId.DIRT_3,
            TerrainId.FOREST_MEDITERRANEAN,
        ),
        OtherInfo.TREE_OLIVE.ID,
        (UnitInfo.GOAT.ID, UnitInfo.IBEX.ID, UnitInfo.WILD_BOAR.ID),
    ),
    "savannah": _look(
        (
            TerrainId.GRASS_DRY,
            TerrainId.GRASS_3,
            TerrainId.GRASS_DRY,
            TerrainId.DIRT_SAVANNAH,
            TerrainId.DIRT_4,
            TerrainId.FOREST_ACACIA,
        ),
        OtherInfo.TREE_ACACIA.ID,
        (UnitInfo.GOAT.ID, UnitInfo.ZEBRA.ID, UnitInfo.WILD_BOAR.ID),
    ),
    "desert": _look(
        (
            TerrainId.DESERT_SAND,
            TerrainId.DIRT_SAVANNAH,
            TerrainId.DESERT_SAND,
            TerrainId.DIRT_3,
            TerrainId.DESERT_CRACKED,
            TerrainId.FOREST_PALM_DESERT,
        ),
        OtherInfo.TREE_PALM_FOREST.ID,
        (UnitInfo.GOAT.ID, UnitInfo.GAZELLE.ID, UnitInfo.WILD_BOAR.ID),
    ),
    "jungle": _look(
        (
            TerrainId.GRASS_JUNGLE,
            TerrainId.GRASS_JUNGLE_RAINFOREST,
            TerrainId.GRASS_2,
            TerrainId.DIRT_2,
            TerrainId.DIRT_MUD,
            TerrainId.FOREST_JUNGLE,
        ),
        OtherInfo.TREE_JUNGLE.ID,
        (UnitInfo.PIG.ID, UnitInfo.DEER.ID, UnitInfo.JAVELINA.ID),
    ),
    "autumn": _look(
        (
            TerrainId.GRASS_1,
            TerrainId.GRASS_3,
            TerrainId.UNDERBRUSH_LEAVES,
            TerrainId.DIRT_1,
            TerrainId.DIRT_2,
            TerrainId.FOREST_AUTUMN,
        ),
        OtherInfo.TREE_OAK_AUTUMN.ID,
        (UnitInfo.TURKEY.ID, UnitInfo.DEER.ID, UnitInfo.WILD_BOAR.ID),
    ),
}


def terrains(biome: str) -> dict[Ground, int]:
    """Return the terrain of each ground. No biome, and the meadow, give the usual ones."""
    return TERRAINS | _LOOKS.get(biome, ({}, {}))[0]


def objects(biome: str) -> dict[Kind, int]:
    """Return the object of each kind."""
    return OBJECTS | _LOOKS.get(biome, ({}, {}))[1]
