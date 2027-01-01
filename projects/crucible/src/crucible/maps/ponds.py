"""Ponds: how large they are, those further out on an open map with few players, and their fish.

The pond near each start is one of its groups.
"""

import math
import random

from crucible.field import Kind
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Blob, Tile
from crucible.maps.terrain import MANY, TOWN, wild_from

TRIES = 40
# By the level of the dial: the tiles of a pond near a start, how wide one further out is, and the fish in each pond.
SIZES = {"none": (16, 28), "ponds": (16, 28), "many": (26, 34), "booming": (36, 46)}
WIDTHS = {"ponds": (2.5, 4.5), "many": (3.2, 4.5), "booming": (4.0, 5.0)}
SHORE_FISH = {"ponds": 3, "many": 5, "booming": 8}  # Villagers reach these from the land
DEEP_FISH = {"ponds": 0, "many": 3, "booming": 7}  # only a Fishing Ship gets these


def size(rng: random.Random, level: str) -> int:
    """Pick the tiles of a pond near a start."""
    return rng.randint(*SIZES[level])


def _room(canvas: Canvas, copies: list[set[Tile]]) -> bool:
    used: set[Tile] = set()
    for tiles in copies:
        if tiles & used or not all(canvas.free_for_water(tile) for tile in tiles):
            return False
        if any(math.dist(tile, (s.x, s.y)) < TOWN for tile in tiles for s in canvas.seats):
            return False
        used |= tiles
    return True


def further_out(canvas: Canvas, archetype: Archetype, level: str) -> None:
    """Add one more pond per player, if there is room for all of them."""
    if level == "none" or archetype.closed or len(canvas.seats) > MANY:
        return
    middle, count = canvas.size / 2, len(canvas.seats)
    for _ in range(TRIES):
        point = (canvas.random.uniform(4, canvas.size - 4), canvas.random.uniform(4, canvas.size - 4))
        if math.dist(point, (middle, middle)) < wild_from(canvas, archetype):
            continue
        pond = Blob.of(canvas.random, point, canvas.random.uniform(*WIDTHS[level]))
        copies = [set(pond.around(middle, math.tau * n / count).tiles(canvas.size)) for n in range(count)]
        if _room(canvas, copies):
            for tiles in copies:
                canvas.flood(tiles)
            return


def _beside(tile: Tile) -> tuple[Tile, ...]:
    x, y = tile
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


def _each(water: set[Tile]) -> list[list[Tile]]:
    """Part the water into its ponds."""
    left, found = set(water), list[list[Tile]]()
    while left:
        pond = [min(left)]
        left.remove(pond[0])
        for tile in pond:  # it grows while it is walked
            more = [each for each in _beside(tile) if each in left]
            left.difference_update(more)
            pond.extend(more)
        found.append(sorted(pond))
    return found


def _spread(canvas: Canvas, tiles: list[Tile], count: int) -> list[Tile]:
    """Pick so many of the tiles, each as far from those before it as there is room."""
    chosen: list[Tile] = []
    left = canvas.random.sample(tiles, len(tiles))
    while left and len(chosen) < count:
        best = max(left, key=lambda tile: min((math.dist(tile, each) for each in chosen), default=0))
        left.remove(best)
        chosen.append(best)
    return chosen


def stock(canvas: Canvas, level: str) -> None:
    """Put the fish into every pond: the same number into each, those of the shore at its edge."""
    if level == "none":
        return
    for pond in _each(canvas.water):
        shore = [tile for tile in pond if any(each not in canvas.water for each in _beside(tile))]
        deep = [tile for tile in pond if tile not in set(shore)]
        for kind, tiles, count in (
            (Kind.SHORE_FISH, shore, SHORE_FISH[level]),
            (Kind.DEEP_FISH, deep, DEEP_FISH[level]),
        ):
            for x, y in _spread(canvas, tiles, count):
                canvas.add(kind, x + 0.5, y + 0.5)
