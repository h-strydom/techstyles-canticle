"""A ring of walls around a start, with four gates."""

import math
import random
from dataclasses import dataclass

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.seats import Seat
from crucible.maps.shapes import Tile

RADIUS = 20  # tiles from the Town Center to the straight sides, more or less
GATE = 4  # tiles

KINDS = {
    "palisade": (Kind.PALISADE, Kind.PALISADE_GATE_X, Kind.PALISADE_GATE_Y),
    "stone": (Kind.WALL, Kind.GATE_X, Kind.GATE_Y),
}


@dataclass(frozen=True)
class Shape:
    """The form of a ring, as a player sees it who looks along the x axis. All players get the same.

    `sides` are the distances to the four straight sides, `cuts` the largest sum of both distances at each corner.
    """

    sides: tuple[int, int, int, int]  # ahead, left, behind, right
    cuts: tuple[int, int, int, int]  # between each side and the next

    @staticmethod
    def of(rng: random.Random) -> "Shape":
        """Return a form that is a little uneven."""
        sides = (rng.randint(19, 21), rng.randint(19, 21), rng.randint(19, 21), rng.randint(19, 21))
        return Shape(sides, (rng.randint(26, 32), rng.randint(26, 32), rng.randint(26, 32), rng.randint(26, 32)))

    def turned(self, quarters: int) -> "Shape":
        """Return the form as a player sees it who looks a number of quarter turns further."""
        by = quarters % 4
        return Shape(_rotated(self.sides, by), _rotated(self.cuts, by))


def _rotated(values: tuple[int, int, int, int], by: int) -> tuple[int, int, int, int]:
    a, b, c, d = (values[(n - by) % 4] for n in range(4))
    return a, b, c, d


def _within(dx: int, dy: int, shape: Shape) -> bool:
    # dx and dy are the corners of a tile; counting from its middle makes the ring the same after a quarter turn.
    a, b = abs(dx + 0.5), abs(dy + 0.5)
    east, south = dx >= 0, dy >= 0
    wide, high = shape.sides[0 if east else 2], shape.sides[1 if south else 3]
    corner = shape.cuts[(0 if south else 3) if east else (1 if south else 2)]
    return a <= wide and b <= high and a + b <= corner


def ring(x: int, y: int, shape: Shape) -> set[Tile]:
    """Return the tiles of the wall around a Town Center, gates too."""
    reach = range(-max(shape.sides) - 1, max(shape.sides) + 1)
    return {
        (x + dx, y + dy)
        for dx in reach
        for dy in reach
        if _within(dx, dy, shape)
        and not all(_within(dx + a, dy + b, shape) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    }


def build(canvas: Canvas, seat: Seat, start: str, shape: Shape) -> None:
    """Wall a start in. The ring is cleared of forest first, and there is open ground in front of each gate."""
    wall, along_x, along_y = KINDS[start]
    own = shape.turned(round(seat.facing / (math.pi / 2)))
    tiles = ring(seat.x, seat.y, own)
    half = GATE // 2
    east, south, west, north = (side - 1 for side in own.sides)
    gates = (
        (along_x, seat.x, seat.y + south + 0.5),
        (along_x, seat.x, seat.y - north - 0.5),
        (along_y, seat.x + east + 0.5, seat.y),
        (along_y, seat.x - west - 0.5, seat.y),
    )
    canvas.forest -= tiles
    for kind, x, y in gates:
        front = {(int(x) + a, int(y) + b) for a in range(-half - 1, half + 1) for b in range(-half - 1, half + 1)}
        canvas.forest -= front
        canvas.keep(front, 1)
        canvas.add(kind, x, y, seat.player)
    for tile in sorted(tiles - canvas.taken):
        canvas.add(wall, tile[0] + 0.5, tile[1] + 0.5, seat.player, margin=0)
