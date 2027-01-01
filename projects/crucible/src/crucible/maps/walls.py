"""A ring of walls around a start, with four gates."""

import math
import random
from dataclasses import dataclass
from functools import cache

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.seats import Seat
from crucible.maps.shapes import Tile

RADIUS = 20  # tiles from the Town Center to the straight sides, more or less
ROUNDNESS = 2.6  # 2 is a circle, a large number a square
OUTSIDE = 4  # tiles outside the ring without forest
INSIDE = 2  # and inside it

KINDS = {
    "palisade": (Kind.PALISADE, Kind.PALISADE_GATE_X, Kind.PALISADE_GATE_Y),
    "fortified": (Kind.FORTIFIED_PALISADE, Kind.PALISADE_GATE_X, Kind.PALISADE_GATE_Y),
    "stone": (Kind.WALL, Kind.GATE_X, Kind.GATE_Y),
}


@dataclass(frozen=True)
class Shape:
    """The form of a ring, as a player sees it who looks along the x axis. All players get the same.

    A rounded square with bumps between the gates. At each gate it is straight.
    """

    sides: tuple[int, int, int, int]  # distance to the gate ahead, left, behind, right
    waves: tuple[tuple[int, float, float], ...]  # (number of bumps, strength, where they begin)

    @staticmethod
    def of(rng: random.Random) -> "Shape":
        """Return a form that is a little uneven."""
        sides = (rng.randint(19, 21), rng.randint(19, 21), rng.randint(19, 21), rng.randint(19, 21))
        return Shape(sides, tuple((n, rng.uniform(0.02, 0.06), rng.uniform(0, math.tau)) for n in (3, 5, 7)))

    def holds(self, x: float, y: float, grown: int = 0) -> bool:
        """Say whether a point, seen from the Town Center along the x axis, lies inside."""
        wide = self.sides[0 if x > 0 else 2] + grown
        high = self.sides[1 if y > 0 else 3] + grown
        reach = math.pow(math.pow(abs(x / wide), ROUNDNESS) + math.pow(abs(y / high), ROUNDNESS), 1 / ROUNDNESS)
        there = math.atan2(y, x)
        bumps = sum(strength * math.sin(n * there + at) for n, strength, at in self.waves)
        return round(reach, 6) <= round(1 + bumps * math.sin(2 * there) ** 2, 6)


def _area(x: int, y: int, shape: Shape, quarters: int, grown: int = 0) -> set[Tile]:
    """Return the tiles inside a ring around a Town Center."""
    return {(x + dx, y + dy) for dx, dy in _inside(shape, quarters % 4, grown)}


@cache
def _inside(shape: Shape, quarters: int, grown: int) -> frozenset[Tile]:
    """Return the same as steps from the Town Center. It is the same for all players, so it is worked out once."""
    span = range(-max(shape.sides) - grown - 4, max(shape.sides) + grown + 4)
    found: set[Tile] = set()
    for dx in span:
        for dy in span:
            # From the middle of the tile, turned back into the frame of the form.
            u, v = dx + 0.5, dy + 0.5
            for _ in range(quarters):
                u, v = v, -u
            if shape.holds(u, v, grown):
                found.add((dx, dy))
    return frozenset(found)


def ring(x: int, y: int, shape: Shape, quarters: int) -> set[Tile]:
    """Return the tiles of the wall around a Town Center, gates too."""
    area = _area(x, y, shape, quarters)
    return {(a, b) for a, b in area if not {(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)} <= area}


def build(canvas: Canvas, seat: Seat, start: str, shape: Shape) -> None:
    """Wall a start in. No forest grows on the ring or close outside it, so that every gate leads out."""
    wall, along_x, along_y = KINDS[start]
    quarters = round(seat.facing / (math.pi / 2)) % 4
    tiles = ring(seat.x, seat.y, shape, quarters)
    around = _area(seat.x, seat.y, shape, quarters, OUTSIDE)
    canvas.forest -= around
    canvas.keep(around - _area(seat.x, seat.y, shape, quarters, -INSIDE), 0)  # the ring and what is close to it
    east, south, west, north = (shape.sides[(n - quarters) % 4] - 1 for n in range(4))
    gates = (
        (along_x, seat.x, seat.y + south + 0.5),
        (along_x, seat.x, seat.y - north - 0.5),
        (along_y, seat.x + east + 0.5, seat.y),
        (along_y, seat.x - west - 0.5, seat.y),
    )
    for kind, x, y in gates:
        canvas.add(kind, x, y, seat.player)
    for tile in sorted(tiles - canvas.taken):
        canvas.add(wall, tile[0] + 0.5, tile[1] + 0.5, seat.player, margin=0)
