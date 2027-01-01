"""Piles and woods that a feature puts where it wants them."""

import math
from collections.abc import Sequence

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Point, Tile

KINDS = {"gold": Kind.GOLD, "stone": Kind.STONE, "berries": Kind.BERRIES, "deer": Kind.DEER}
SPREAD = {"gold": 3.0, "stone": 3.0, "berries": 3.0, "deer": 5.0}  # tiles from the middle of a pile


def pile(canvas: Canvas, wanted: Sequence[tuple[str, int, Point]], room: set[Tile]) -> set[Tile] | None:
    """Put all these piles into the room, or none. Return their tiles, or nothing where one does not fit."""
    used: set[Tile] = set()
    found: list[tuple[str, list[Tile]]] = []
    for name, count, (x, y) in wanted:
        reach = range(-int(SPREAD[name]) - 1, int(SPREAD[name]) + 2)
        near = [(int(x) + dx, int(y) + dy) for dx in reach for dy in reach]
        free = [t for t in near if t in room and t not in used and canvas.free(t)]
        free.sort(key=lambda t: (math.dist((t[0] + 0.5, t[1] + 0.5), (x, y)) + (t[0] * 7 + t[1] * 13) % 5 / 4, t))
        if len(free) < count:
            return None
        found.append((name, free[:count]))
        # A way stays between two piles.
        used |= {(a + dx, b + dy) for a, b in free[:count] for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)}
    for name, tiles in found:
        for x, y in tiles:
            canvas.add(KINDS[name], x + 0.5, y + 0.5, margin=2)
    return {t for _, tiles in found for t in tiles}


def wood(canvas: Canvas, tiles: set[Tile]) -> set[Tile]:
    """Grow trees on these tiles where nothing else is. Return where they grow."""
    grown = tiles - canvas.kept - canvas.taken - canvas.water - canvas.ways
    canvas.forest |= grown
    return grown
