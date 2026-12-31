"""Cliffs stand on flat ground. Inside a ring of them the land rises, and shows bare earth."""

import math

from crucible.field import Ground, Kind
from crucible.maps import finish
from crucible.maps.canvas import Canvas
from crucible.maps.land.feature import Feature

PATCH = 7  # of the pattern of bare earth
FOOT = 4  # tiles inside the ring that stay flat, where the cliffs stand
TOP = 6  # levels of the peak above the land around it
FLAT_BESIDE = 2  # tiles around a cliff without any height


def _flatten(canvas: Canvas, heights: bytearray) -> None:
    size, reach = canvas.size, range(-FLAT_BESIDE, FLAT_BESIDE + 1)
    for thing in canvas.things:
        if thing.kind is Kind.CLIFF:
            for x, y in thing.tiles():
                for a, b in ((x + dx, y + dy) for dx in reach for dy in reach):
                    if 0 <= a < size and 0 <= b < size:
                        heights[b * size + a] = 0


def raised(canvas: Canvas, feature: Feature, soil: bytes, heights: bytes) -> tuple[bytes, bytes]:
    """Return the ground and the heights: flat at all cliffs, and a mountain on the zone of the feature."""
    if not any(thing.kind is Kind.CLIFF for thing in canvas.things):
        return soil, heights
    size, middle = canvas.size, canvas.size / 2
    ground, high = bytearray(soil), bytearray(heights)
    _flatten(canvas, high)
    far = max((math.dist((x + 0.5, y + 0.5), (middle, middle)) for x, y in feature.zone), default=0.0)
    for x, y in feature.zone:
        inside = far - FOOT - math.dist((x + 0.5, y + 0.5), (middle, middle))
        ground[y * size + x] = Ground.DIRT if (x * 3 + y * 5) % PATCH < PATCH // 2 else Ground.EARTH
        # A step for every two tiles, so that the slope is one that the game can draw.
        high[y * size + x] = max(0, min(TOP, int(inside // 2)))
    found = list(high)
    finish.smooth(found, size)
    return bytes(ground), bytes(found)
