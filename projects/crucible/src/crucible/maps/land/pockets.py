"""Opens what forests shut in by chance: a few trees go, so that everything that is gathered can be walked to.

Forests grow after everything else stands, and with other rock about they can close a ring around a pile or a herd.
"""

from collections import deque

from crucible.field import BLOCKS, GATES
from crucible.maps.canvas import Canvas
from crucible.maps.check_ways import GATHERED, MINED, around
from crucible.maps.shapes import Tile
from crucible.maps.walk import beside, reachable


def _way(canvas: Canvas, start: Tile, found: set[Tile], solid: set[Tile]) -> list[Tile]:
    """Return the tiles from a shut-in place to open land, through trees if it must."""
    came: dict[Tile, Tile] = {start: start}
    todo = deque([start])
    while todo:
        here = todo.popleft()
        if here in found:
            way = [here]
            while came[way[-1]] != way[-1]:
                way.append(came[way[-1]])
            return way
        for there in beside(here):
            if there not in came and there not in solid and all(0 <= v < canvas.size for v in there):
                came[there] = here
                todo.append(there)
    return []


def open_up(canvas: Canvas, keep: frozenset[Tile]) -> None:
    """Cut a way to all that the first player cannot walk to. The trees in `keep` are those of a feature."""
    town = canvas.things[0]  # the first Town Center
    passable = GATES.union(MINED)
    solid = {tile for t in canvas.things if t.kind in BLOCKS and t.kind not in passable for tile in t.tiles()}
    solid |= canvas.forest & keep
    mined = {tile for t in canvas.things if t.kind in passable for tile in t.tiles()}
    wanted = [(int(t.x), int(t.y)) for t in canvas.things if t.kind in GATHERED]
    found = reachable(canvas.size, (solid | canvas.forest) - mined, around(town))
    for tile in wanted:
        if tile not in found:
            way = _way(canvas, tile, found, solid)
            canvas.forest -= set(way)
            if way:
                found |= reachable(canvas.size, (solid | canvas.forest) - mined, way)
