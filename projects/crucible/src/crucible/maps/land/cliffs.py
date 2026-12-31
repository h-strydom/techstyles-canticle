"""Lines of cliff. A piece fills three tiles by three, and its frame follows from the pieces beside it.

Which frame joins which pieces was read from the cliffs of the kept missions of AoE1 (`borrowed/aoe1-de/missions`),
and was not yet seen in AoE2.
"""

import math
from collections.abc import Sequence

from crucible.field import Kind, Thing
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Point, Tile

PIECE = 3  # tiles
LEG = 4  # pieces that a line goes before it may turn again, so that no corner follows on another
BEND_CHANCE = 0.35  # that a loose cliff turns at a piece
APART = 12  # tiles between two loose cliffs

Cell = tuple[int, int]

NORTH, SOUTH, WEST, EAST = (0, -1), (0, 1), (-1, 0), (1, 0)
SIDES = (NORTH, SOUTH, WEST, EAST)
# The frame of a piece with these neighbours, and how far off the middle of its place it stands.
PIECES: dict[frozenset[Cell], tuple[int, float, float]] = {
    frozenset((NORTH, SOUTH)): (1, 0.0, 0.0),
    frozenset((WEST, EAST)): (4, 0.0, 0.0),
    frozenset((NORTH, EAST)): (3, 0.0, 0.0),
    frozenset((WEST, SOUTH)): (15, 0.0, 0.0),
    frozenset((WEST, NORTH)): (6, -0.5, 0.0),
    frozenset((EAST, SOUTH)): (0, 0.0, 0.5),
    frozenset((EAST,)): (16, 0.0, 0.0),
    frozenset((WEST,)): (17, 0.0, 0.0),
    frozenset((SOUTH,)): (18, 0.0, 0.0),
    frozenset((NORTH,)): (19, 0.0, 0.0),
}


def _cell(point: Point) -> Cell:
    return int(point[0] // PIECE), int(point[1] // PIECE)


def line(points: Sequence[Point]) -> list[Cell]:
    """Return the places of a cliff through these points: each beside the one before, never over a corner."""
    found = [_cell(points[0])]
    for point in points[1:]:
        (x, y), (to_x, to_y) = found[-1], _cell(point)
        # The longer leg first, so that a short step does not stand between two turns.
        legs = [(0, to_x), (1, to_y)] if abs(to_x - x) >= abs(to_y - y) else [(1, to_y), (0, to_x)]
        for axis, goal in legs:
            here = found[-1]
            step = 1 if goal > here[axis] else -1
            for value in range(here[axis] + step, goal + step, step):
                found.append((value, here[1]) if axis == 0 else (here[0], value))
    return found


def _drawn(canvas: Canvas, length: int) -> list[Cell]:
    """Return the places of a loose cliff: it goes on, and now and then bends to one side or the other."""
    most = canvas.size // PIECE
    here = (canvas.random.randrange(most), canvas.random.randrange(most))
    heading = canvas.random.choice((NORTH, SOUTH, WEST, EAST))
    found, turned_last = [here], True
    for _ in range(length - 1):
        if not turned_last and canvas.random.random() < BEND_CHANCE:
            side = canvas.random.choice((1, -1))
            heading, turned_last = (heading[1] * side, heading[0] * side), True
        else:
            turned_last = False
        here = (here[0] + heading[0], here[1] + heading[1])
        found.append(here)
    return found


def _room(canvas: Canvas, cells: list[Cell], shut: frozenset[Tile], away: float) -> bool:
    most = canvas.size // PIECE
    for cell in cells:
        if not (0 <= cell[0] < most and 0 <= cell[1] < most):
            return False
        x, y = cell[0] * PIECE, cell[1] * PIECE
        tiles = [(x + dx, y + dy) for dx in range(-1, PIECE + 1) for dy in range(-1, PIECE + 1)]
        if shut.intersection(tiles) or not all(canvas.free(tile) for tile in tiles):
            return False
        if any(math.dist((x + 1.5, y + 1.5), (s.x, s.y)) < away for s in canvas.seats):
            return False
    return True


def scatter(canvas: Canvas, total: int, length: tuple[int, int], away: float, shut: frozenset[Tile]) -> None:
    """Put short cliffs about the open land, as the game does: each by itself, not one for each player.

    None comes near a start, another cliff or the tiles in `shut`. One that finds no room is left out: they are
    there for the look of the land.
    """
    taken: set[Tile] = set(shut)
    for _ in range(total):
        for _ in range(80):
            cells = _drawn(canvas, canvas.random.randint(*length))
            if _room(canvas, cells, frozenset(taken), away):
                build(canvas, set(cells))
                for x, y in cells:
                    reach = range(-APART, APART + PIECE)
                    taken |= {(x * PIECE + dx, y * PIECE + dy) for dx in reach for dy in reach}
                break


def build(canvas: Canvas, cells: set[Cell]) -> None:
    """Put a piece on each place that lies on the map."""
    most = canvas.size // PIECE
    cells = {(x, y) for x, y in cells if 0 <= x < most and 0 <= y < most}
    for x, y in sorted(cells):
        beside = frozenset(step for step in (NORTH, SOUTH, WEST, EAST) if (x + step[0], y + step[1]) in cells)
        straight = (1, 0.0, 0.0) if beside >= {NORTH, SOUTH} else (4, 0.0, 0.0)
        frame, dx, dy = PIECES.get(beside, straight)
        canvas.put(Thing(Kind.CLIFF, x * PIECE + 1.5 + dx, y * PIECE + 1.5 + dy, frame=frame), margin=2)
