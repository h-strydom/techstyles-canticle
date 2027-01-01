"""The forests of an open map with levels: some near each start, and wild ones further out."""

import math
from dataclasses import replace

from crucible.maps import terrain
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.land import amounts
from crucible.maps.land.turns import frame
from crucible.maps.shapes import Blob, Tile, turned

GROWTH = 8  # steps that a woodline may grow to make up for what stands in its way


def _turns(canvas: Canvas, wood: Blob, *, walled: bool) -> list[set[Tile]]:
    """Return the tiles that a woodline can take at each start, turned around it, to keep the distance."""
    first = canvas.seats[0]
    found: list[set[Tile]] = []
    for seat in canvas.seats:
        turn = frame(seat, walled=walled) - frame(first, walled=walled)
        dx, dy = turned((wood.x - first.x, wood.y - first.y), turn)
        copy = Blob(seat.x + dx, seat.y + dy, wood.radius, wood.waves, wood.seed, turn)
        found.append(set(copy.tiles(canvas.size)) - canvas.kept - canvas.taken - canvas.water - canvas.ways)
    return found


def _near(canvas: Canvas, level: str, *, walled: bool) -> None:
    sizes = list(amounts.WOODLINES[level])
    canvas.random.shuffle(sizes)
    first = canvas.seats[0]
    for number, tiles in enumerate(sizes):
        angle = first.angle + math.tau * (number + canvas.random.uniform(0.2, 0.8)) / len(sizes)
        x, y = turned((canvas.random.uniform(17, 21), 0), angle)
        wood = Blob.of(canvas.random, (first.x + x, first.y + y), math.sqrt(tiles / math.pi), rough=0.2)
        copies = _turns(canvas, wood, walled=walled)
        # What lies around a start takes some of the room, so the wood grows until it holds its trees.
        for _ in range(GROWTH):
            if min(map(len, copies)) >= tiles:
                break
            wood = replace(wood, radius=wood.radius + 0.4)
            copies = _turns(canvas, wood, walled=walled)
        for copy in copies:
            terrain.grow(canvas, copy)


def grow(canvas: Canvas, archetype: Archetype, level: str, extra: int = 0, *, walled: bool = False) -> None:
    """Grow the forests that a level of wood asks for, and `extra` trees besides."""
    for seat in canvas.seats:
        canvas.keep(Blob(seat.x, seat.y, terrain.TOWN, (), 0).tiles(canvas.size), 0)
    _near(canvas, level, walled=walled)
    count = len(canvas.seats)
    wild = round(amounts.WILD_WOOD[level] * canvas.size**2) + extra
    wanted = len(canvas.forest) + wild
    inner = terrain.wild_from(canvas, archetype)
    # One forest after another, until they cover their part: what stands in the way takes some of each.
    for _ in range(3 * round(wild / count / amounts.WILD_TILES) + 1):
        if len(canvas.forest) >= wanted:
            break
        point = terrain.somewhere(canvas, 32, inner=inner)
        blob = Blob.of(canvas.random, point, canvas.random.uniform(3.4, 6.0), rough=0.3)
        for copy in terrain.copies(canvas, blob):
            terrain.grow(canvas, set(copy.tiles(canvas.size)))
