"""A band of rock: a cliff along each arm, and in a band of mines patches of them in its gaps.

Cliffs close the band, so that its passages are the only ways through. A patch stands where pieces of the cliff
are left out, two to four tiles thick.
"""

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.land import amounts, cliffs
from crucible.maps.land.course import Course
from crucible.maps.land.passages import Opening, is_open
from crucible.maps.shapes import Tile

MINES = {"gold": Kind.GOLD, "stone": Kind.STONE}
PATCH = 18  # tiles of a mine patch, about
STEP = 2  # places that the line goes before it may turn
CELL = 9  # tiles that the place of one cliff piece holds


def _arm(canvas: Canvas, course: Course, angle: float, openings: list[Opening]) -> list[cliffs.Cell]:
    """Return the places of the cliff along one arm, from the middle outwards, without those of the passages."""
    # Short legs, so that a slanting line stays close to the course and a passage cuts it cleanly.
    step, length = STEP * cliffs.PIECE, course.length(angle) - 0.5
    points = [course.at(angle, min(n * step, length)) for n in range(int(length // step) + 2)]
    most = canvas.size // cliffs.PIECE
    return [
        (x, y)
        for x, y in dict.fromkeys(cliffs.line(points))
        if 0 <= x < most and 0 <= y < most and not is_open((x * cliffs.PIECE + 1, y * cliffs.PIECE + 1), openings, 0.0)
    ]


def _core(cell: cliffs.Cell, cells: set[cliffs.Cell]) -> set[Tile]:
    """Return the tiles that close a place on their own: two wide towards each neighbour."""
    x, y = cell[0] * cliffs.PIECE, cell[1] * cliffs.PIECE
    found = {(x + 1, y + 1), (x + 2, y + 1), (x + 1, y + 2), (x + 2, y + 2)}
    for dx, dy in cliffs.SIDES:
        if (cell[0] + dx, cell[1] + dy) in cells:
            out = {-1: 0, 1: 2}
            found |= {(x + out[dx], y + n) for n in (1, 2)} if dx else {(x + n, y + out[dy]) for n in (1, 2)}
    return found


def _patch(canvas: Canvas, held: list[cliffs.Cell], cells: set[cliffs.Cell], tiles: int, clear: set[Tile]) -> set[Tile]:
    """Fill the places of a patch, and let it spread unevenly until it holds its tiles."""
    found = set[Tile]().union(*(_core(cell, cells) for cell in held)) - clear
    while len(found) < tiles:
        beside = {(x + dx, y + dy) for x, y in found for dx, dy in cliffs.SIDES} - found - clear
        room = sorted(tile for tile in beside if canvas.free(tile))
        if not room:
            break
        found.add(canvas.random.choice(room))
    return found


def mines(canvas: Canvas, course: Course, openings: list[Opening], band: str, clear: set[Tile]) -> set[Tile]:
    """Lay the band of a resource: about `total` mines in patches, spread alike over the arms, and cliff between.

    Returns the tiles of the mines.
    """
    kind, total = MINES[band], amounts.HELD[band] * len(canvas.seats)
    arms = [_arm(canvas, course, angle, openings) for angle in course.arms]
    cells = {cell for arm in arms for cell in arm}
    per_arm = total / len(arms)
    patches = max(1, round(per_arm / PATCH))
    tiles = round(per_arm / patches)
    wide = max(1, round(tiles / CELL))
    held: list[list[cliffs.Cell]] = []
    for arm in arms:
        for number in range(patches):
            first = int((number + 0.5) * len(arm) / patches) - wide // 2
            held.append(arm[first : first + wide])
    cliffs.build(canvas, cells - {cell for patch in held for cell in patch})
    found: set[Tile] = set()
    for patch in held:
        spots = _patch(canvas, patch, cells, tiles, clear)
        for x, y in sorted(spots):
            if canvas.free((x, y)):
                canvas.add(kind, x + 0.5, y + 0.5, margin=1)
                found.add((x, y))
    return found


def bare(canvas: Canvas, course: Course, openings: list[Opening]) -> None:
    """Lay a band of nothing but cliff."""
    cliffs.build(canvas, {cell for angle in course.arms for cell in _arm(canvas, course, angle, openings)})


def seal(canvas: Canvas, course: Course, clear: set[Tile]) -> None:
    """Close the few tiles at the edge of the map that no cliff piece fits on, with trees."""
    end = canvas.size // cliffs.PIECE * cliffs.PIECE
    canvas.forest |= {(x, y) for x, y in course.within(1.5) - clear if x >= end or y >= end}
