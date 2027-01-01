"""What makes a map look like land and not like a plan: heights, mixed ground and small things lying about."""

import math
import random

from crucible.field import Ground, Kind
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Blob, Tile
from crucible.maps.terrain import TOWN
from crucible.maps.walk import around_tile, beside

PATCH = 9  # tiles between the points that the mix of the ground is drawn from
GRASSES = ((0.30, Ground.GRASS_LUSH), (0.62, Ground.GRASS), (0.74, Ground.GRASS_DRY), (1.0, Ground.DIRT))
# What grows on each ground, and on which part of its tiles: read from the terrains of the game's data.
GROWS = {
    Ground.GRASS: {Kind.TUFT: 0.06, Kind.PLANT: 0.01},
    Ground.GRASS_LUSH: {Kind.TUFT: 0.08, Kind.SHRUB: 0.02},
    Ground.GRASS_DRY: {Kind.TUFT: 0.05, Kind.DEAD_PLANT: 0.01},
    Ground.DIRT: {Kind.DEAD_PLANT: 0.01, Kind.TUFT: 0.02},
    Ground.EARTH: {Kind.DEAD_PLANT: 0.02},
}
AT_THE_EDGE = {Kind.FERN: 0.12, Kind.STUMP: 0.02, Kind.SHRUB: 0.05}  # of a forest
TREES_AWAY, BOULDERS_AWAY = 13, 18  # tiles from every Town Center
TREE_ON, BOULDER_ON = 90, 350  # open tiles for each group of lone trees, and for each rock
DRY_IN_THE_PIT = 0.7  # of the mix, from which the pit shows other earth


def _noise(rng: random.Random, size: int) -> list[float]:
    """Return a smooth value from 0 to 1 for each tile."""
    points = size // PATCH + 2
    grid = [[rng.random() for _ in range(points)] for _ in range(points)]
    found: list[float] = []
    for y in range(size):
        row, v = divmod(y / PATCH, 1)
        for x in range(size):
            column, u = divmod(x / PATCH, 1)
            low, high = grid[int(row)], grid[int(row) + 1]
            top = low[int(column)] * (1 - u) + low[int(column) + 1] * u
            bottom = high[int(column)] * (1 - u) + high[int(column) + 1] * u
            found.append(top * (1 - v) + bottom * v + rng.uniform(-0.06, 0.06))
    return found


def ground(canvas: Canvas) -> bytes:
    """Return the ground of every tile."""
    size = canvas.size
    mix = _noise(canvas.random, size)
    found = bytearray(next((g for limit, g in GRASSES if value <= limit), Ground.DIRT) for value in mix)
    for x, y in canvas.pit:
        found[y * size + x] = Ground.EARTH if mix[y * size + x] < DRY_IN_THE_PIT else Ground.DIRT
    for x, y in canvas.water:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= x + dx < size and 0 <= y + dy < size:
                    found[(y + dy) * size + x + dx] = Ground.BEACH
    for x, y in canvas.water:
        found[y * size + x] = Ground.WATER
    for x, y in canvas.forest:
        found[y * size + x] = Ground.FOREST
    return bytes(found)


def _flat(canvas: Canvas) -> set[Tile]:
    towns = {tile for s in canvas.seats for tile in Blob(s.x, s.y, TOWN, (), 0).tiles(canvas.size)}
    shores = {(x + dx, y + dy) for x, y in canvas.water for dx in range(-2, 3) for dy in range(-2, 3)}
    return towns | shores | canvas.flat


def smooth(heights: list[int], size: int) -> None:
    """Lower what rises by more than one step from a neighbour, corners too, which the game cannot draw."""
    for order in (range(size * size), range(size * size - 1, -1, -1)):
        for n in order:
            if heights[n] <= 1:  # nothing lies below 0, so it cannot rise by more than one step
                continue
            y, x = divmod(n, size)
            first, end = max(0, x - 1), min(size, x + 2)
            lowest = min(
                min(heights[b * size + first : b * size + end]) for b in range(max(0, y - 1), min(size, y + 2))
            )
            heights[n] = min(heights[n], lowest + 1)


def heights(canvas: Canvas, archetype: Archetype) -> bytes:
    """Return the height of every tile: hills on an open map, and a pit that lies lower than the land around it."""
    size, centre = canvas.size, canvas.size / 2
    base = 2 if canvas.pit else 0
    found = [base] * (size * size)
    for x, y in canvas.pit:
        found[y * size + x] = 0
    for _ in range(archetype.hills):
        x, y = canvas.random.uniform(6, size - 6), canvas.random.uniform(6, size - 6)
        hill = Blob.of(canvas.random, (x, y), canvas.random.uniform(5, 10))
        for copy in (hill.around(centre, math.tau * n / len(canvas.seats)) for n in range(len(canvas.seats))):
            for level, part in ((1, 1.0), (2, 0.5)):
                smaller = Blob(copy.x, copy.y, copy.radius * part, copy.waves, copy.seed, copy.angle)
                for a, b in smaller.tiles(size):
                    found[b * size + a] = max(found[b * size + a], base + level)
    for x, y in _flat(canvas):
        if 0 <= x < size and 0 <= y < size:
            found[y * size + x] = (
                base if (x, y) not in canvas.water and not canvas.pit else min(found[y * size + x], base)
            )
    smooth(found, size)
    return bytes(found)


def _open(canvas: Canvas, away: float) -> list[Tile]:
    """Return the tiles with nothing on them or beside them, this far from every Town Center, in a random order."""
    span = range(2, canvas.size - 2)
    found = [
        (x, y)
        for x in span
        for y in span
        if (x, y) not in canvas.kept and all(math.dist((x, y), (s.x, s.y)) >= away for s in canvas.seats)
    ]
    found = [t for t in found if canvas.free(t) and all(map(canvas.free, around_tile(t)))]
    canvas.random.shuffle(found)
    return found


def lone_trees(canvas: Canvas) -> None:
    """Strew trees over the open land, alone or two and three together. They leave a way around them."""
    spots = _open(canvas, TREES_AWAY)
    for spot in spots[: len(spots) // TREE_ON]:
        tiles = [spot]
        for _ in range(canvas.random.choice((0, 0, 1, 2))):
            x, y = tiles[-1]
            tiles.append((x + canvas.random.choice((-1, 0, 1)), y + canvas.random.choice((-1, 1))))
        for tile in tiles:
            # An earlier group may have come close by now.
            if canvas.free(tile) and tile not in canvas.kept and all(map(canvas.free, {*around_tile(tile)} - {*tiles})):
                canvas.add(Kind.TREE, tile[0] + 0.5, tile[1] + 0.5, margin=0)


def _boulders(canvas: Canvas) -> None:
    spots = _open(canvas, BOULDERS_AWAY)
    for spot in spots[: len(spots) // BOULDER_ON]:
        if all(map(canvas.free, around_tile(spot))):
            canvas.add(Kind.BOULDER, spot[0] + 0.5, spot[1] + 0.5, margin=0)


def decorate(canvas: Canvas, soil: bytes) -> None:
    """Strew what the game grows on each ground, ferns and stumps along the forests, and a few rocks.

    On a map that the game makes, the grounds grow this by themselves. In a scenario they do not.
    """
    _boulders(canvas)
    rng = canvas.random
    for number, each in enumerate(soil):
        y, x = divmod(number, canvas.size)
        grows = GROWS.get(Ground(each), {})
        if any(near in canvas.forest for near in beside((x, y))):
            grows = {**grows, **AT_THE_EDGE}
        if not grows or not canvas.free((x, y)):
            continue
        roll = rng.random()
        for kind, part in grows.items():
            roll -= part
            if roll < 0:
                canvas.add(kind, x + 0.5, y + 0.5, margin=0)
                break
