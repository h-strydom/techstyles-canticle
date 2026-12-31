"""What makes a map look like land and not like a plan: heights, mixed ground and small things lying about."""

import math
import random

from crucible.field import Ground, Kind
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Blob, Tile
from crucible.maps.terrain import TOWN

PATCH = 9  # tiles between the points that the mix of the ground is drawn from
GRASSES = ((0.30, Ground.GRASS_LUSH), (0.62, Ground.GRASS), (0.74, Ground.GRASS_DRY), (1.0, Ground.DIRT))
ONE_IN = 45  # open tiles with one small thing on them
DRY_IN_THE_PIT = 0.7  # of the mix, from which the pit shows other earth
FIRST_SCREEN = 22  # tiles from a Town Center that the first view shows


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


def decorate(canvas: Canvas) -> None:
    """Strew grass and plants, some of them in small clumps, and only single ones near a start."""
    kinds = (Kind.TUFT, Kind.TUFT, Kind.PLANT)
    for _ in range(canvas.size * canvas.size // (ONE_IN * 3)):
        x, y = canvas.random.randrange(1, canvas.size - 1), canvas.random.randrange(1, canvas.size - 1)
        kind = canvas.random.choice(kinds)
        near = any(math.dist((x, y), (s.x, s.y)) <= FIRST_SCREEN for s in canvas.seats)
        for _ in range(1 if near else canvas.random.randint(1, 5)):
            tile = (x + canvas.random.randint(-2, 2), y + canvas.random.randint(-2, 2))
            if canvas.free(tile):
                canvas.add(kind, tile[0] + 0.5, tile[1] + 0.5, margin=0)
