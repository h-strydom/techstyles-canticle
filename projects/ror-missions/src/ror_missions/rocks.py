"""Picks a picture for each rock, so that no two of the same stand close together.

In Return of Rome the direction of a rock chooses its picture. The owner likes the dark rocks, and wants the pictures
"a bit more randomly picked", and never the same one near its twin (2026-12-27).
"""

import math
from collections.abc import Iterable, Mapping

from ror_missions.conversion import new_direction, pictures
from ror_missions.originals import Object

APART = 12  # Tiles. Beyond that nobody sees two rocks as the same one.
type Spot = tuple[float, float]


def _mixed(spot: Spot) -> int:
    """Give a number that looks random, and is the same for the same place in every build."""
    number = (int(spot[0] * 2) * 73856093) ^ (int(spot[1] * 2) * 19349663)
    number = (number ^ (number >> 13)) * 1274126177
    return (number ^ (number >> 16)) & 0x7FFFFFFF


def looks(things: Iterable[Object]) -> Mapping[Spot, float]:
    """Give the picture of each thing that has several to pick from, by its place.

    One after the other takes a picture that nobody has within APART, or else the one whose twin is farthest away.
    """
    choices = {(thing.x, thing.y): found for thing in things if (found := pictures(thing.kind))}
    picked: dict[Spot, float] = {}
    for spot in sorted(choices, key=lambda each: (_mixed(each), each)):
        shapes = choices[spot]
        twin = dict.fromkeys(shapes, float(APART))
        for other, shape in picked.items():
            if shape in twin:
                twin[shape] = min(twin[shape], math.dist(spot, other))
        farthest = max(twin.values())
        free = [shape for shape in shapes if twin[shape] == farthest]
        picked[spot] = free[_mixed(spot) // 7 % len(free)]
    return picked


def direction(thing: Object, shown: Mapping[Spot, float]) -> float:
    """Return where a thing looks on the new map. `shown` holds the pictures of the rocks."""
    if pictures(thing.kind):
        return shown[thing.x, thing.y]
    return new_direction(thing.kind, thing.rotation)
