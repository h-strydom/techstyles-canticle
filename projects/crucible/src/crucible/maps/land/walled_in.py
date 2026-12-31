"""Lines of cliff that shut land off: laid cell by cell, and closed with trees where no piece fits."""

import math
from collections.abc import Callable

from crucible.field import GATES, WALLS
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.land import cliffs
from crucible.maps.shapes import Point, Tile

WALL_CLEAR = 4.0  # tiles from a wall to the line that a cliff follows


def short_of_walls(canvas: Canvas, points: list[Point]) -> float:
    """Return how far from these points a cliff's line may run before it meets the nearest wall."""
    walls = [(t.x, t.y) for t in canvas.things if t.kind in WALLS or t.kind in GATES]
    return min((math.dist(wall, point) for wall in walls for point in points), default=math.inf) - WALL_CLEAR


PIECE = range(cliffs.PIECE)


def lay(canvas: Canvas, cells: set[cliffs.Cell], is_way: Callable[[Tile], bool]) -> set[cliffs.Cell]:
    """Build a cliff on these cells but not where a way leads through, and close its ends at the edge of the map.

    Returns the cells that have cliff.

    Raises:
        NoPlaceError: a cliff would stand on a wall or a building.
    """
    most = canvas.size // cliffs.PIECE
    half = cliffs.PIECE // 2
    found = {
        (x, y)
        for x, y in cells
        if 0 <= x < most and 0 <= y < most and not is_way((x * cliffs.PIECE + half, y * cliffs.PIECE + half))
    }
    tiles = {(x * cliffs.PIECE + dx, y * cliffs.PIECE + dy) for x, y in found for dx in PIECE for dy in PIECE}
    if tiles & canvas.taken:
        raise NoPlaceError
    cliffs.build(canvas, found)
    # The last tiles of the map hold no piece.
    end = most * cliffs.PIECE
    for x, y in found:
        for axis, cell in enumerate((x, y)):
            if cell == most - 1:
                along = (y if axis == 0 else x) * cliffs.PIECE
                beyond = [(a, b) for a in range(end, canvas.size) for b in range(along, along + cliffs.PIECE)]
                canvas.forest |= set(beyond) if axis == 0 else {(b, a) for a, b in beyond}
    return found
