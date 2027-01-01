"""Passes: a dry strip across the map between two lines of cliffs with gaps, forest along their outer side.

Most of all four resources lies in the strip.
"""

import math
from itertools import pairwise

from crucible.field import Kind
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.dials import Dials
from crucible.maps.land import central, cliffs, walled_in
from crucible.maps.land.course import Course, borders
from crucible.maps.land.feature import Feature
from crucible.maps.land.hoard import pile, wood
from crucible.maps.land.passages import Opening, is_open, openings
from crucible.maps.shapes import Point, Tile

WIDE = 0.11  # half the strip, as a part of the map
LEAST, ROOM = 6.0, 18  # tiles: half the narrowest strip, and from a Town Center to its cliffs
THICK = (2.0, 5.0)  # of the forest outside the cliffs
INSIDE_WOOD = 0.3  # the part of the trees that stands in the strip
CLUMP = 30  # trees in one clump inside
NEAR = 14  # tiles around the strip without loose cliffs
TRIES = 60


def _samples(course: Course) -> list[Point]:
    return [course.at(a, n) for a in course.arms for n in range(0, int(course.length(a) * 1.3), 2)]


def _half(canvas: Canvas, samples: list[Point]) -> float:
    nearest = min(math.dist((s.x, s.y), point) for s in canvas.seats for point in samples)
    half = min(WIDE * canvas.size, nearest - ROOM, walled_in.short_of_walls(canvas, samples))
    if half < LEAST:
        raise NoPlaceError
    return half


def _beside(course: Course, angle: float, far: float, aside: float) -> Point:
    x, y = course.at(angle, far)
    return x - aside * math.sin(angle), y + aside * math.cos(angle)


def _lines(course: Course, half: float, samples: list[Point]) -> set[cliffs.Cell]:
    """Return the cells of the cliffs: between each two arms, one line that follows both at `half` from them."""
    arms = sorted(course.arms, key=lambda a: a % math.tau)
    found: set[cliffs.Cell] = set()
    for one, other in pairwise([*arms, arms[0]]):
        reach = int(course.length(one) + half), int(course.length(other) + half)
        points = [_beside(course, one, far, half) for far in range(reach[0], -1, -5)]
        points += [_beside(course, other, far, -half) for far in range(0, reach[1] + 5, 5)]
        kept = [p for p in points if min(math.dist(p, s) for s in samples) >= half - 1.5]
        if kept:
            found |= set(cliffs.line(kept))
    return found


def _outer(canvas: Canvas, course: Course, half: float, trees: int, ways: list[Opening]) -> set[Tile]:
    """Grow forest outside the cliffs, but not before the gaps."""
    length = 2 * sum(course.length(angle) for angle in course.arms)
    thick = min(THICK[1], max(THICK[0], trees / length))
    ring = course.within(half + 3 + thick, ragged=1.5) - course.within(half + 3)
    grown = {t for t in ring if not is_open(t, ways, half + thick + 3)}
    return wood(canvas, grown)


def _before(canvas: Canvas, samples: list[Point], room: set[Tile], half: float, count: int) -> set[Tile]:
    """Put a pile of gold into the strip before each player, so that it is about as near for everybody.

    Those of one team can have the same spot nearest, so a pile moves along the strip until it has room.
    """
    piled: set[Tile] = set()
    part = canvas.random.uniform(0.3, 0.9) * (half - 3)
    for seat in canvas.seats:
        x, y = min(samples, key=lambda p: math.dist(p, (seat.x, seat.y)))
        far = math.dist((x, y), (seat.x, seat.y))
        dx, dy = (seat.x - x) / far, (seat.y - y) / far
        for attempt in range(TRIES):
            shift = canvas.random.uniform(-6, 6) * (1 + attempt / 20)
            found = pile(canvas, [("gold", count, (x + part * dx - shift * dy, y + part * dy + shift * dx))], room)
            if found is not None:
                piled |= found
                break
        else:
            raise NoPlaceError
    return piled


def _fill(canvas: Canvas, course: Course, room: set[Tile], half: float, held: central.Central) -> set[Tile]:
    """Put the piles into the strip: gold before each player, all else in the same place on every arm.

    Returns their tiles.
    """
    samples = _samples(course)
    first, *others = central.split(held.gold, 7) or [0]
    piled = _before(canvas, samples, room, half, first) if first else set[Tile]()
    rest = [("gold", n) for n in others] + [each for each in central.stock(held) if each[0] != "gold"]
    stock = [each for each in rest for _ in canvas.seats]
    for start in range(0, len(stock), len(course.arms)):
        group = stock[start : start + len(course.arms)]
        for _ in range(TRIES):
            far = canvas.random.random()
            aside = canvas.random.uniform(3 - half, half - 3)
            centres = [_beside(course, a, 6 + far * (course.length(a) - 14), aside) for a in course.arms]
            found = pile(canvas, [(name, count, at) for (name, count), at in zip(group, centres, strict=False)], room)
            if found is not None:
                piled |= found
                break
        else:
            raise NoPlaceError
    return piled


def _clumps(canvas: Canvas, room: set[Tile], trees: int) -> None:
    spots = sorted(room)
    for _ in range(trees // CLUMP):
        x, y = canvas.random.choice(spots)
        _ = wood(canvas, {t for t in room if math.dist(t, (x, y)) <= math.sqrt(CLUMP / math.pi)})


def build(canvas: Canvas, dials: Dials) -> Feature:
    """Lay the strip with its cliffs, its forests and all it holds."""
    course = Course(canvas.size, borders(canvas), canvas.random.uniform(0, 6.283), canvas.random.uniform(34, 52))
    ways = openings(canvas, course, dials["passages"])
    samples = _samples(course)
    half = _half(canvas, samples)
    held = central.central(dials, canvas.size, len(canvas.seats))
    trees = held.trees * len(canvas.seats)
    _ = walled_in.lay(canvas, _lines(course, half, samples), lambda tile: is_open(tile, ways, half))
    gaps = {t for t in course.within(half + NEAR) if is_open(t, ways, half)}
    canvas.keep(gaps, 0)
    canvas.taken |= gaps
    outer = _outer(canvas, course, half, round(trees * (1 - INSIDE_WOOD)), ways)
    room = course.within(half - 3) - canvas.taken
    piled = _fill(canvas, course, room, half, held)
    _clumps(canvas, room, max(0, trees - len(outer)))
    canvas.keep(course.within(half + 4), 0)
    sand = frozenset(course.within(half - 2, ragged=4.0))
    return Feature(Kind.GOLD, frozenset(piled), frozenset(course.within(half + NEAR)), sand=sand)
