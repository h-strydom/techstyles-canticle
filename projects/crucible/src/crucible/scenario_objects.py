"""The numbers of the game for what a map is made of, and for the pictures of its units."""

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.terrains import TerrainId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.field import Ground, Kind

OBJECTS: dict[Kind, int] = {
    Kind.TOWN_CENTER: BuildingInfo.TOWN_CENTER.ID,
    Kind.HOUSE: BuildingInfo.HOUSE.ID,
    Kind.BARRACKS: BuildingInfo.BARRACKS.ID,
    Kind.MILL: BuildingInfo.MILL.ID,
    Kind.LUMBER_CAMP: BuildingInfo.LUMBER_CAMP.ID,
    Kind.MINING_CAMP: BuildingInfo.MINING_CAMP.ID,
    Kind.BLACKSMITH: BuildingInfo.BLACKSMITH.ID,
    Kind.VILLAGER: UnitInfo.VILLAGER_MALE.ID,
    Kind.SCOUT: UnitInfo.SCOUT_CAVALRY.ID,
    Kind.MILITIA: UnitInfo.MILITIA.ID,
    Kind.KING: UnitInfo.KING.ID,
    Kind.TREE: OtherInfo.TREE_OAK.ID,
    Kind.GOLD: OtherInfo.GOLD_MINE.ID,
    Kind.STONE: OtherInfo.STONE_MINE.ID,
    Kind.BERRIES: OtherInfo.FORAGE_BUSH.ID,
    Kind.SHEEP: UnitInfo.SHEEP.ID,
    Kind.DEER: UnitInfo.DEER.ID,
    Kind.BOAR: UnitInfo.WILD_BOAR.ID,
    Kind.PALISADE: BuildingInfo.PALISADE_WALL.ID,
    # Which gate lies along which axis was not yet seen in the game.
    Kind.PALISADE_GATE_X: BuildingInfo.PALISADE_GATE_SOUTHWEST_TO_NORTHEAST.ID,
    Kind.PALISADE_GATE_Y: BuildingInfo.PALISADE_GATE_NORTHWEST_TO_SOUTHEAST.ID,
    Kind.WALL: BuildingInfo.STONE_WALL.ID,
    Kind.GATE_X: BuildingInfo.GATE_SOUTHWEST_TO_NORTHEAST.ID,
    Kind.GATE_Y: BuildingInfo.GATE_NORTHWEST_TO_SOUTHEAST.ID,
    # What lies about was seen in the game. Flowers 1 was too, and looks like forage bushes.
    Kind.RELIC: OtherInfo.RELIC.ID,
    # Of a cliff, the frame says which piece it is (`CLIFFS`).
    Kind.CLIFF: OtherInfo.CLIFF_DEFAULT_1.ID,
    Kind.WOLF: UnitInfo.GREY_WOLF.ID,
    Kind.ROCK: OtherInfo.ROCK_1.ID,
    # Not yet seen in the game, as the fortified palisade with its gates of plain palisade.
    Kind.FORTIFIED_PALISADE: BuildingInfo.FORTIFIED_PALISADE_WALL.ID,
    Kind.OUTPOST: BuildingInfo.OUTPOST.ID,
    Kind.TOWER: BuildingInfo.WATCH_TOWER.ID,
    Kind.CASTLE: BuildingInfo.CASTLE.ID,
    Kind.ARCHERY_RANGE: BuildingInfo.ARCHERY_RANGE.ID,
    Kind.STABLE: BuildingInfo.STABLE.ID,
    Kind.TUFT: OtherInfo.GRASS_GREEN.ID,
    Kind.PLANT: OtherInfo.PLANT.ID,
}
# The frames that are not of the first piece of a cliff: its two other corners. Read from the cliffs of the kept
# missions of AoE1, and not yet seen in AoE2.
CLIFFS: dict[int, int] = {6: OtherInfo.CLIFF_DEFAULT_5.ID, 0: OtherInfo.CLIFF_DEFAULT_7.ID}
TERRAINS: dict[Ground, int] = {
    Ground.GRASS: TerrainId.GRASS_1,
    Ground.GRASS_LUSH: TerrainId.GRASS_2,
    Ground.GRASS_DRY: TerrainId.GRASS_3,
    Ground.DIRT: TerrainId.DIRT_1,
    Ground.EARTH: TerrainId.DIRT_2,
    Ground.FOREST: TerrainId.FOREST_OAK,
    Ground.BEACH: TerrainId.BEACH,
    Ground.WATER: TerrainId.WATER_SHALLOW,
}


def icon_of(unit: int) -> int:
    return UnitInfo.from_id(unit).ICON_ID
