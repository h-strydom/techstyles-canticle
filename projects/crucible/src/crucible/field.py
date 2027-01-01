"""The map of a battle, as plain values. Nothing here knows the form of a file of the game.

A place is counted in tiles. The middle of the tile (x, y) is at (x + 0.5, y + 0.5).
"""

from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum, IntEnum

NOBODY, YOU, ENEMY = 0, 1, 2


class Kind(Enum):
    """What stands on a map. A gate is four tiles long, along x or along y."""

    TOWN_CENTER = "town center"
    HOUSE = "house"
    BARRACKS = "barracks"
    MILL = "mill"
    LUMBER_CAMP = "lumber camp"
    MINING_CAMP = "mining camp"
    BLACKSMITH = "blacksmith"
    VILLAGER = "villager"
    SCOUT = "scout"
    MILITIA = "militia"
    KING = "king"
    TREE = "tree"
    GOLD = "gold"
    STONE = "stone"
    BERRIES = "berries"
    SHEEP = "sheep"
    DEER = "deer"
    BOAR = "boar"
    PALISADE = "palisade"
    PALISADE_GATE_X = "palisade gate along x"
    PALISADE_GATE_Y = "palisade gate along y"
    WALL = "stone wall"
    GATE_X = "stone gate along x"
    GATE_Y = "stone gate along y"
    RELIC = "relic"
    SHORE_FISH = "shore fish"
    DEEP_FISH = "deep fish"
    CLIFF = "cliff"
    ROCK = "rock"
    WOLF = "wolf"
    TUFT = "tuft of grass"
    PLANT = "plant"
    SHRUB = "shrub"
    FERN = "fern"
    DEAD_PLANT = "dead plant"
    STUMP = "stump"
    BOULDER = "boulder"  # a rock that stands in the way, unlike `ROCK`
    FORTIFIED_PALISADE = "fortified palisade"
    OUTPOST = "outpost"
    TOWER = "watch tower"
    CASTLE = "castle"
    ARCHERY_RANGE = "archery range"
    STABLE = "stable"
    SITE = "site"  # a monument or ruins; `frame` says which (`sites/data.py`)


GATES = frozenset({Kind.PALISADE_GATE_X, Kind.PALISADE_GATE_Y, Kind.GATE_X, Kind.GATE_Y})
WALLS = frozenset({Kind.PALISADE, Kind.FORTIFIED_PALISADE, Kind.WALL}) | GATES
FISH = frozenset({Kind.SHORE_FISH, Kind.DEEP_FISH})
DECORATION = frozenset(  # nobody gathers it and it is in nobody's way
    {Kind.TUFT, Kind.PLANT, Kind.SHRUB, Kind.FERN, Kind.DEAD_PLANT, Kind.STUMP, Kind.ROCK}
)

# Half the width along x and y of what fills its place. What is not listed walks, or lies flat.
BLOCKS: dict[Kind, tuple[float, float]] = {
    Kind.TOWN_CENTER: (2.0, 2.0),
    Kind.HOUSE: (1.0, 1.0),
    **dict.fromkeys((Kind.BARRACKS, Kind.ARCHERY_RANGE, Kind.STABLE, Kind.BLACKSMITH), (1.5, 1.5)),
    Kind.CASTLE: (2.0, 2.0),
    Kind.SITE: (1.0, 1.0),
    **dict.fromkeys((Kind.LUMBER_CAMP, Kind.MINING_CAMP, Kind.MILL), (1.0, 1.0)),
    **dict.fromkeys((Kind.OUTPOST, Kind.TOWER, Kind.FORTIFIED_PALISADE), (0.5, 0.5)),
    Kind.CLIFF: (1.5, 1.5),
    **dict.fromkeys(
        (Kind.TREE, Kind.GOLD, Kind.STONE, Kind.BERRIES, Kind.PALISADE, Kind.WALL, Kind.BOULDER), (0.5, 0.5)
    ),
    **dict.fromkeys((Kind.PALISADE_GATE_X, Kind.GATE_X), (2.0, 0.5)),
    **dict.fromkeys((Kind.PALISADE_GATE_Y, Kind.GATE_Y), (0.5, 2.0)),
}


class Ground(IntEnum):
    """What a tile is made of."""

    GRASS = 0
    GRASS_LUSH = 1
    GRASS_DRY = 2
    DIRT = 3
    EARTH = 4
    FOREST = 5
    BEACH = 6
    WATER = 7


@dataclass(frozen=True)
class Thing:
    """One object of the map. `player` 0 is nobody."""

    kind: Kind
    x: float
    y: float
    player: int = NOBODY
    frame: int = 0  # which picture it shows, where that is its shape: a cliff

    def half(self) -> float:
        """Return half its width, of what fills its place."""
        return BLOCKS.get(self.kind, (0.5, 0.5))[0]

    def tiles(self) -> Iterator[tuple[int, int]]:
        """Give the tiles that it stands on."""
        wide, high = BLOCKS.get(self.kind, (0.5, 0.5))
        for y in range(int(self.y - high + 0.01), int(self.y + high - 0.01) + 1):
            for x in range(int(self.x - wide + 0.01), int(self.x + wide - 0.01) + 1):
                yield x, y


@dataclass(frozen=True)
class Field:
    """A square land map. `ground` and `heights` hold one value per tile, row by row; empty means flat grass."""

    size: int
    things: tuple[Thing, ...]
    ground: bytes = b""
    heights: bytes = b""
    teams: tuple[int, ...] = ()  # of player 1, 2 and so on; empty means everyone against everyone
    biome: str = ""  # of `maps/biomes.py`, for the look only; empty means meadow

    def start(self, player: int) -> Thing:
        """Return the Town Center of a player."""
        return next(thing for thing in self.things if thing.player == player and thing.kind is Kind.TOWN_CENTER)

    def players(self) -> tuple[int, ...]:
        """Return the numbers of the players who have a Town Center."""
        return tuple(sorted({thing.player for thing in self.things if thing.kind is Kind.TOWN_CENTER}))

    def water(self) -> set[tuple[int, int]]:
        """Return the tiles of water."""
        return {(n % self.size, n // self.size) for n, ground in enumerate(self.ground) if ground == Ground.WATER}

    def blocked(self) -> set[tuple[int, int]]:
        """Return the tiles that nobody can walk on or build on."""
        filled = {tile for thing in self.things if thing.kind in BLOCKS for tile in thing.tiles()}
        return filled | self.water()
