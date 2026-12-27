"""The ground of a mission before its terrains get their names of Return of Rome.

The original has single tiles and small spots of road beside forests and cliffs, which it blends into pale patches.
Return of Rome draws each as clear paving, so the owner saw "roads in place of other terrain" (Egypt 4, 2026-12-27).
Such a spot takes the ground around it. Real roads are long, and stay. The rule comes from the owner's older converter.
"""

from collections import Counter
from collections.abc import Iterator

ROADS = frozenset({32, 33})  # Road Stone and Road Sand, in the numbers of the original.
SHORTEST = 8  # Tiles that touch, also at a corner. Less than that is no road.
# Open ground. A spot never becomes forest, beach or water, which would change where one can walk, build or land.
OPEN = frozenset({0, 6, 23, 24, 25, 26, 27, 28, 29, 30, 31, 34})


def _around(place: int, width: int, far: int = 1) -> Iterator[int]:
    x, y = place % width, place // width
    for other_y in range(max(0, y - far), min(width, y + far + 1)):
        for other_x in range(max(0, x - far), min(width, x + far + 1)):
            yield other_y * width + other_x


def _spots(terrain: bytes, width: int) -> Iterator[set[int]]:
    left = {place for place, kind in enumerate(terrain) if kind in ROADS}
    while left:
        spot: set[int] = set()
        edge = {left.pop()}
        while edge:
            spot |= edge
            edge = {other for place in edge for other in _around(place, width)} & left
            left -= edge
        yield spot


def _open_ground(terrain: bytes, width: int, place: int) -> int:
    for far in range(1, width):
        near = Counter(terrain[other] for other in _around(place, width, far) if terrain[other] in OPEN)
        if near:
            return near.most_common(1)[0][0]
    return terrain[place]


def without_spots_of_road(terrain: bytes, width: int) -> bytes:
    """Return the ground, still in the numbers of the original, with every small spot of road as what lies around it."""
    changed = bytearray(terrain)
    for spot in _spots(terrain, width):
        if len(spot) < SHORTEST:
            for place in spot:
                changed[place] = _open_ground(terrain, width, place)
    return bytes(changed)
