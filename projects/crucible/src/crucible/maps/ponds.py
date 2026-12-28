"""Ponds further out on an open map with few players. The pond near each start is one of its groups."""

import math

from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Blob, Tile
from crucible.maps.terrain import MANY, TOWN, wild_from

TRIES = 40


def _room(canvas: Canvas, copies: list[set[Tile]]) -> bool:
    used: set[Tile] = set()
    for tiles in copies:
        if tiles & used or not all(canvas.free_for_water(tile) for tile in tiles):
            return False
        if any(math.dist(tile, (s.x, s.y)) < TOWN for tile in tiles for s in canvas.seats):
            return False
        used |= tiles
    return True


def further_out(canvas: Canvas, archetype: Archetype) -> None:
    """Add one more pond per player, if there is room for all of them."""
    if archetype.closed or len(canvas.seats) > MANY:
        return
    middle, count = canvas.size / 2, len(canvas.seats)
    for _ in range(TRIES):
        point = (canvas.random.uniform(4, canvas.size - 4), canvas.random.uniform(4, canvas.size - 4))
        if math.dist(point, (middle, middle)) < wild_from(canvas, archetype):
            continue
        pond = Blob.of(canvas.random, point, canvas.random.uniform(2.5, 4.5))
        copies = [set(pond.around(middle, math.tau * n / count).tiles(canvas.size)) for n in range(count)]
        if _room(canvas, copies):
            for tiles in copies:
                canvas.flood(tiles)
            return
