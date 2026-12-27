"""The ground of a mission before its terrains get their names of Return of Rome.

The original has single tiles and small spots of road beside forests and cliffs, which it blends into pale patches.
Return of Rome draws each as clear paving, so the owner saw "roads in place of other terrain" (Egypt 4, 2026-12-27).
Such a spot takes the ground around it. Real roads are long, and stay. The rule comes from the owner's older converter,
which left holes in worn roads of paving and gravel. So here gravel comes first.
"""

from collections import Counter
from collections.abc import Iterator

PAVING = 32  # Road Stone, in the numbers of the original. Road Sand becomes desert, so it never shows as paving.
WORN = frozenset({29, 33})  # Gravel and Road Sand, which go on where the paving of a road ends.
SHORTEST = 8  # Tiles that touch, also at a corner. Less than that is no road.
# Open ground. A spot never becomes forest, beach or water, which would change where one can walk, build or land.
OPEN = frozenset({0, 6, 23, 24, 25, 26, 27, 28, 29, 30, 31, 34})


def _around(place: int, width: int, far: int = 1) -> Iterator[int]:
    x, y = place % width, place // width
    for other_y in range(max(0, y - far), min(width, y + far + 1)):
        for other_x in range(max(0, x - far), min(width, x + far + 1)):
            yield other_y * width + other_x


def _spots(terrain: bytes, width: int) -> Iterator[set[int]]:
    left = {place for place, kind in enumerate(terrain) if kind == PAVING}
    while left:
        spot: set[int] = set()
        edge = {left.pop()}
        while edge:
            spot |= edge
            edge = {other for place in edge for other in _around(place, width)} & left
            left -= edge
        yield spot


def _most(ground: bytearray, width: int, place: int, far: int, kinds: frozenset[int]) -> int | None:
    near = Counter(ground[other] for other in _around(place, width, far) if ground[other] in kinds)
    return near.most_common(1)[0][0] if near else None


def _fill(ground: bytearray, width: int, spot: set[int]) -> None:
    """Fill a spot from its edge inwards. Where it touches a worn road, the road goes on through it first."""
    steps = [(1, WORN), *((far, OPEN) for far in range(1, width))]
    while spot:
        for far, kinds in steps:
            found = {place: _most(ground, width, place, far, kinds) for place in sorted(spot)}
            ring = {place: kind for place, kind in found.items() if kind is not None}
            if ring:
                break
        else:
            return
        for place, kind in ring.items():
            ground[place] = kind
        spot = spot - ring.keys()


def without_spots_of_road(terrain: bytes, width: int) -> bytes:
    """Return the ground, still in the numbers of the original, with every small spot of paving as what is around it."""
    ground = bytearray(terrain)
    for spot in _spots(terrain, width):
        if len(spot) < SHORTEST:
            _fill(ground, width, spot)
    return bytes(ground)
