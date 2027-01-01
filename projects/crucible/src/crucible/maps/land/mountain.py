"""Cliffs stand on flat ground. Inside a ring of them the land rises, and shows bare earth."""

import math

from crucible.field import Ground, Kind
from crucible.maps import finish
from crucible.maps.canvas import Canvas
from crucible.maps.land.feature import Feature
from crucible.maps.shapes import Tile, jitter

PATCH = 7  # of the pattern of bare earth
FOOT = 4  # tiles inside the ring that stay flat, where the cliffs stand
TOP = 6  # levels of the peak above the land around it
HILL_TOP = 4  # of a hill in a row of them
FLAT_BESIDE = 2  # tiles around a cliff without any height


def _flatten(canvas: Canvas, heights: bytearray) -> None:
    size, reach = canvas.size, range(-FLAT_BESIDE, FLAT_BESIDE + 1)
    for thing in canvas.things:
        if thing.kind is Kind.CLIFF:
            for x, y in thing.tiles():
                for a, b in ((x + dx, y + dy) for dx in reach for dy in reach):
                    if 0 <= a < size and 0 <= b < size:
                        heights[b * size + a] = 0


def _hills(size: int, tiles: frozenset[Tile], ground: bytearray, high: bytearray) -> None:
    """Raise the land inside the cliffs of the hills, a step for every two tiles from their rim."""
    left, inside = set(tiles), 0
    while left:
        rim = {(x, y) for x, y in left if not {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} <= left}
        for x, y in rim:
            ground[y * size + x] = Ground.DIRT if (x * 3 + y * 5) % PATCH < PATCH // 2 else Ground.EARTH
            high[y * size + x] = max(0, min(HILL_TOP, (inside - FOOT) // 2 + 1))
        left -= rim
        inside += 1


def raised(canvas: Canvas, feature: Feature, soil: bytes, heights: bytes) -> tuple[bytes, bytes]:
    """Return the ground and the heights: flat at all cliffs, and a mountain on the zone of the feature."""
    if not any(thing.kind is Kind.CLIFF for thing in canvas.things):
        return soil, heights
    size, middle = canvas.size, canvas.size / 2
    ground, high = bytearray(soil), bytearray(heights)
    _flatten(canvas, high)
    far = max((math.dist((x + 0.5, y + 0.5), (middle, middle)) for x, y in feature.peak), default=0.0)
    for x, y in feature.peak:
        inside = far - FOOT - math.dist((x + 0.5, y + 0.5), (middle, middle))
        ground[y * size + x] = Ground.DIRT if (x * 3 + y * 5) % PATCH < PATCH // 2 else Ground.EARTH
        # A step for every two tiles, so that the slope is one that the game can draw.
        high[y * size + x] = max(0, min(TOP, int(inside // 2)))
    _hills(size, feature.hills, ground, high)
    for x, y in feature.sand - canvas.forest:
        ground[y * size + x] = Ground.EARTH if jitter(x // 3, y // 3, 3) > 0 else Ground.DIRT
    found = list(high)
    finish.smooth(found, size)
    return bytes(ground), bytes(found)
