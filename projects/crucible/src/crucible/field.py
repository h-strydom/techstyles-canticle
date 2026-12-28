"""The map of a battle, as plain values. Nothing here knows the form of a file of the game.

A place is counted in tiles. The middle of the tile (x, y) is at (x + 0.5, y + 0.5).
"""

from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum

NOBODY, YOU, ENEMY = 0, 1, 2
PLAYERS = (YOU, ENEMY)


class Kind(Enum):
    """What stands on a map."""

    TOWN_CENTER = "town center"
    HOUSE = "house"
    BARRACKS = "barracks"
    VILLAGER = "villager"
    SCOUT = "scout"
    MILITIA = "militia"
    TREE = "tree"
    GOLD = "gold"
    STONE = "stone"
    BERRIES = "berries"
    SHEEP = "sheep"
    DEER = "deer"
    BOAR = "boar"


# Half the width of what fills its place. What walks is not in the way.
BLOCKS = {
    Kind.TOWN_CENTER: 2.0,
    Kind.HOUSE: 1.0,
    Kind.BARRACKS: 1.5,
    Kind.TREE: 0.5,
    Kind.GOLD: 0.5,
    Kind.STONE: 0.5,
    Kind.BERRIES: 0.5,
}


@dataclass(frozen=True)
class Thing:
    """One object of the map. `player` 0 is nobody."""

    kind: Kind
    x: float
    y: float
    player: int = NOBODY

    def tiles(self) -> Iterator[tuple[int, int]]:
        """Give the tiles that it stands on."""
        half = BLOCKS.get(self.kind, 0.5)
        for y in range(int(self.y - half + 0.01), int(self.y + half - 0.01) + 1):
            for x in range(int(self.x - half + 0.01), int(self.x + half - 0.01) + 1):
                yield x, y


@dataclass(frozen=True)
class Field:
    """A square, flat land map. Under each tree the ground is forest, and everywhere else it is grass."""

    size: int
    things: tuple[Thing, ...]

    def start(self, player: int) -> Thing:
        """Return the Town Center of a player."""
        return next(thing for thing in self.things if thing.player == player and thing.kind is Kind.TOWN_CENTER)

    def blocked(self) -> set[tuple[int, int]]:
        """Return the tiles that nobody can walk on or build on."""
        return {tile for thing in self.things if thing.kind in BLOCKS for tile in thing.tiles()}
