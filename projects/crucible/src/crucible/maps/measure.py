"""What one player finds near the start: how much of each, and how far on foot."""

import math
from dataclasses import dataclass

from crucible.field import BLOCKS, Field, Kind, Thing
from crucible.maps.shapes import Tile
from crucible.maps.walk import beside, distances

NEAR = 30  # tiles in a straight line within which the resources of a player count
FAR_ON_FOOT = 45.0
RESOURCES = (Kind.TREE, Kind.GOLD, Kind.STONE, Kind.BERRIES, Kind.SHEEP, Kind.DEER, Kind.BOAR)


@dataclass(frozen=True)
class Found:
    """Of one kind: how many can be reached, and the way to the nearest."""

    count: int = 0
    nearest: float = math.inf


def near(field: Field, start: Thing, blocked: set[Tile]) -> dict[Kind, Found]:
    """Look around a start. What blocks is reached from a tile beside it, an animal on its own tile."""
    around = [beyond for tile in start.tiles() for beyond in beside(tile)]
    reach = distances(field.size, blocked, around, FAR_ON_FOOT)
    found = {kind: Found() for kind in RESOURCES}
    for thing in field.things:
        if thing.kind not in found or math.dist((thing.x, thing.y), (start.x, start.y)) > NEAR:
            continue
        tile = (int(thing.x), int(thing.y))
        ways = beside(tile) if thing.kind in BLOCKS else (tile,)
        length = min((reach[way] for way in ways if way in reach), default=math.inf)
        # Wood counts whether or not a Villager can reach that tree today: the forest opens as it is cut.
        if length < math.inf or thing.kind is Kind.TREE:
            old = found[thing.kind]
            found[thing.kind] = Found(old.count + 1, min(old.nearest, length))
    return found
