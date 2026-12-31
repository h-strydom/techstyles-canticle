"""The rich Pit: a round middle that holds most of everything, ringed by cliffs, with arms of cliff between the lands.

Those of one team share a land, with an opening into the middle before each of them; a player alone has two, or one
where the ring is short. So every way to an enemy leads through the middle.
"""

import math

from crucible.field import Kind
from crucible.maps import terrain
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.dials import Dials
from crucible.maps.land import central, cliffs, walled_in
from crucible.maps.land.course import Course, borders
from crucible.maps.land.feature import Feature
from crucible.maps.land.hoard import KINDS, wood
from crucible.maps.shapes import Blob, Point, Tile, turned

WIDE = 0.23  # the radius of the middle, as a part of the map
LEAST, ROOM = 12.0, 20  # tiles: the smallest middle, and from a Town Center to its ring
MOUTH = 6.0  # tiles from the middle of an opening to its ends
TWO_MOUTHS = 44.0  # tiles of ring from which a land gets two openings
CORNERS = 36  # points that the ring goes through
WOOD_PART = 0.2  # of the middle that trees may take
CLUMP = 30
NEAR = 10  # tiles around the middle without loose cliffs
TRIES = 60


def _radius(canvas: Canvas) -> float:
    middle = canvas.size / 2
    nearest = min(math.dist((s.x, s.y), (middle, middle)) for s in canvas.seats)
    centre = [(middle, middle)]
    radius = min(WIDE * canvas.size, nearest - ROOM, walled_in.short_of_walls(canvas, centre))
    if radius < LEAST:
        raise NoPlaceError
    return radius


def _on(canvas: Canvas, far: float, angle: float) -> Point:
    x, y = turned((far, 0), angle)
    return canvas.size / 2 + x, canvas.size / 2 + y


def _mouths(arms: tuple[float, ...], radius: float, players: list[float]) -> list[float]:
    """Return the direction of each opening. A land that a team shares has one before each of them.

    A land of one player has two at its thirds, or one in its middle where the ring is short.
    """
    ring = sorted(a % math.tau for a in arms)
    found: list[float] = []
    for one, other in zip(ring, [*ring[1:], ring[0] + math.tau], strict=True):
        span = other - one
        theirs = [p for p in players if (p - one) % math.tau < span]
        if len(theirs) > 1:
            found += theirs
            continue
        count = 2 if span * radius >= TWO_MOUTHS else 1
        found += [one + span * (n + 1) / (count + 1) for n in range(count)]
    return found


def _cliffs(canvas: Canvas, radius: float) -> list[float]:
    """Lay the ring and the arms. Return the direction of each opening."""
    arms = borders(canvas)
    points = [_on(canvas, radius, math.tau * n / CORNERS) for n in range(CORNERS + 1)]
    cells = set(cliffs.line(points))
    course = Course(canvas.size, arms, canvas.random.uniform(0, 6.283), canvas.random.uniform(34, 52))
    for angle in arms:
        # Short steps and on past the edge, or a leg runs along the edge and leaves a way behind it.
        far = range(int(radius), int(course.length(angle)) + 4 * cliffs.PIECE, cliffs.PIECE)
        cells |= set(cliffs.line([_on(canvas, radius, angle), *(course.at(angle, d) for d in far)]))
    mouths = _mouths(arms, radius, [seat.angle for seat in canvas.seats])
    holes = [_on(canvas, radius, a) for a in mouths]
    _ = walled_in.lay(canvas, cells, lambda t: any(math.dist((t[0] + 0.5, t[1] + 0.5), h) < MOUTH for h in holes))
    return mouths


def _turns(canvas: Canvas) -> list[float]:
    return [seat.angle - canvas.seats[0].angle for seat in canvas.seats]


def _fill(canvas: Canvas, radius: float, held: central.Central) -> set[Tile]:
    """Put the piles into the middle, turned around it for each player. Return their tiles."""
    before = len(canvas.things)
    for name, count in central.stock(held):
        for _ in range(TRIES):
            out = (radius - 6) * math.sqrt(canvas.random.uniform(0.04, 1))
            at = _on(canvas, out, canvas.random.uniform(0, math.tau))
            if terrain.piles(canvas, KINDS[name], count, at, 1.6):
                break
        else:
            raise NoPlaceError
    return {(int(t.x), int(t.y)) for t in canvas.things[before:]}


def _woods(canvas: Canvas, radius: float, trees: int) -> None:
    """Grow clumps in the middle, alike for all, as many as leave room to walk."""
    most = WOOD_PART * math.pi * radius**2
    clumps = max(1, round(min(trees * len(canvas.seats), most) / len(canvas.seats) / CLUMP))
    inside = set(Blob(canvas.size / 2, canvas.size / 2, radius - 3, (), 0).tiles(canvas.size))
    for _ in range(clumps):
        at = _on(canvas, canvas.random.uniform(radius * 0.3, radius - 5), canvas.random.uniform(0, math.tau))
        blob = Blob.of(canvas.random, at, math.sqrt(CLUMP / math.pi), rough=0.3)
        for turn in _turns(canvas):
            _ = wood(canvas, set(blob.around(canvas.size / 2, turn).tiles(canvas.size)) & inside)


def build(canvas: Canvas, dials: Dials) -> Feature:
    """Lay the cliffs and fill the middle."""
    radius = _radius(canvas)
    mouths = _cliffs(canvas, radius)
    for angle in mouths:
        way = {(int(x), int(y)) for x, y in (_on(canvas, radius + n, angle) for n in range(-8, 9))}
        canvas.keep(way, 2)
        canvas.ways |= way
    held = central.central(dials, canvas.size, len(canvas.seats))
    piled = _fill(canvas, radius, held)
    _woods(canvas, radius, held.trees)
    inside = set(Blob(canvas.size / 2, canvas.size / 2, radius + 3, (), 0).tiles(canvas.size))
    canvas.keep(inside, 0)
    clear = Blob(canvas.size / 2, canvas.size / 2, radius + NEAR, (), 0).tiles(canvas.size)
    sand = Blob.of(canvas.random, (canvas.size / 2, canvas.size / 2), radius - 2, rough=0.08).tiles(canvas.size)
    return Feature(Kind.GOLD, frozenset(piled), frozenset(clear), sand=frozenset(sand))
