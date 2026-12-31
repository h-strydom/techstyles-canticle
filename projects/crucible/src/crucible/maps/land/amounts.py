"""How much of everything a map with levels holds: the one place for it.

Normal is the Arabia of the game, read from its random map scripts (`Arabia.rms`, version 3.3, and what it includes
from `includes/`) on 2026-12-31. Where the game picks by chance, the number here is the mean. Every map with levels
takes its amounts from here and only places them differently. All counts are for one player unless they say
otherwise.

- Gold: piles of 7, 4, 4, and one of 3 far out. Stone: 5, 4, and 3 far out.
- Food: 4 Sheep at home and 2 pairs further out, 2 Boar, 6 Forage Bushes, and Deer: 2 to 4 near and 2 to 4 far. Half
  of the games have small game (6 to 8 pheasants, twice) instead of the Deer, which we do not place.
- Wood: 2 to 5 forests of 55 to 100 tiles at each start (the mean is 250 tiles), wild forests on 8 to 9 in 100 of the
  map in clumps of about 70 tiles, 5 single trees at home, and 24 single trees on each 10,000 tiles.
- On the whole map: Relics by its size, 4 wolves on each 10,000 tiles, a few short cliffs, and about 17 in 100 of
  it raised in small hills.

Low and high are our own steps from normal, and very low is only for the resource that a feature holds.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Piles:
    """Mines of one resource: piles near the start, and one further out (0 for none)."""

    near: tuple[int, ...]
    far: int = 0

    @property
    def at_home(self) -> int:
        """Return what lies near the start."""
        return sum(self.near)


GOLD = {
    "very low": Piles((4,), 2),
    "low": Piles((7, 4)),
    "normal": Piles((7, 4, 4), 3),
    "high": Piles((9, 5, 5), 4),
}
STONE = {"very low": Piles((3,), 2), "low": Piles((5, 3)), "normal": Piles((5, 4), 3), "high": Piles((7, 5), 4)}


@dataclass(frozen=True)
class Food:
    """Animals and bushes. `pairs` counts the pairs of Sheep beside the four at home."""

    pairs: int
    boar: int
    bushes: tuple[int, ...]
    deer: int  # near the start
    far_deer: int

    @property
    def total(self) -> int:
        """Return the food that it holds."""
        return (4 + 2 * self.pairs) * 100 + self.boar * 340 + sum(self.bushes) * 125 + (self.deer + self.far_deer) * 140


# Very low stays above a third: a start needs enough food for a normal opening.
FOOD = {
    "very low": Food(1, 1, (6,), 0, 0),
    "low": Food(1, 1, (6,), 3, 0),
    "normal": Food(2, 2, (6,), 3, 3),
    "high": Food(3, 3, (6, 3), 4, 4),
}

# The forests near a start, in tiles.
WOODLINES = {
    "very low": (55, 55),
    "low": (55, 55, 55),
    "normal": (65, 65, 120),
    "high": (70, 120, 120),
}
# The part of the map that wild forests cover.
WILD_WOOD = {"very low": 0.045, "low": 0.055, "normal": 0.085, "high": 0.115}
WILD_TILES = 70  # in one wild forest
# Trees for each player in a band or a pit of wood: what very low takes from the starts and the open land (about 420),
# and about a third more, so that it is worth a fight.
HELD_WOOD = 550
# Mines for each player in a band or a pit: what very low takes from the starts (12 gold, 7 stone), and half of
# normal on top.
HELD = {"gold": 21, "stone": 13}
# Single trees out in the open, on each 10,000 tiles.
STRAGGLERS = {"very low": 8, "low": 16, "normal": 24, "high": 32}

# By the size of the map in the game (`includes/relics.inc`). Low is two thirds of it, high four thirds.
RELICS = {120: 5, 144: 6, 168: 7, 200: 8, 220: 9}
RELIC_STEP = {"low": 2 / 3, "normal": 1.0, "high": 4 / 3}

WOLVES = 4  # on each 10,000 tiles
SMALLEST = 120  # tiles of the side of the smallest map
# Lines of loose cliff on a map of 120 tiles, and by its area on a larger one. `Arabia.rms` names 1 to 3 in most
# games. The file that it takes its cliffs from reads other names, which would give 3 to 5 on each 10,000 tiles;
# which of the two the game follows, the files do not say.
CLIFFS = (1, 3)
CLIFF_PIECES = (4, 6)  # the length of one
HILLS = 0.17  # of the map
