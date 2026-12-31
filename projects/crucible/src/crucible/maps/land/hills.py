"""Hill Country: a row of hills across the map, each ringed by cliffs, with the ways between them."""

import math

from crucible.field import Kind
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.land import cliffs, walled_in
from crucible.maps.land.course import Course, borders
from crucible.maps.land.feature import Feature
from crucible.maps.land.passages import Opening, is_open, openings
from crucible.maps.shapes import Tile

WIDE = 0.085  # half a hill, as a part of the map
LEAST, ROOM = 5.0, 17  # tiles: half of the thinnest hill, and from a Town Center to a hill
SWELL = 0.3  # how much a hill swells and narrows
EDGE_CLIFFS = (2, 5)  # loose ones along the edge of the map: how many, and how long
EDGE_BAND = 16  # tiles from the edge where they lie
ROCK_EVERY = 40  # tiles of a hill with one rock on them
NEAR = 14  # tiles around the hills without other loose cliffs
AROUND = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def _half(canvas: Canvas, course: Course) -> float:
    samples = [course.at(a, n) for a in course.arms for n in range(0, int(course.length(a)), 3)]
    nearest = min(math.dist((s.x, s.y), point) for s in canvas.seats for point in samples)
    half = min(WIDE * canvas.size, min(nearest - ROOM, walled_in.short_of_walls(canvas, samples)) / (1 + SWELL))
    if half < LEAST:
        raise NoPlaceError
    return half


def _zone(canvas: Canvas, course: Course, half: float, ways: list[Opening]) -> set[Tile]:
    """Return the tiles of the hills: along each arm, swelling and narrowing, without the passages."""
    found: set[Tile] = set()
    phase = canvas.random.uniform(0, math.tau)
    for angle in course.arms:
        for far in range(0, int(course.length(angle) + half), 2):
            wide = half * (1 + SWELL * math.sin(math.tau * far / (2.8 * half) + phase))
            x, y = course.at(angle, far)
            reach = range(-int(wide) - 1, int(wide) + 2)
            found |= {
                (int(x) + dx, int(y) + dy)
                for dx in reach
                for dy in reach
                if math.hypot(int(x) + dx + 0.5 - x, int(y) + dy + 0.5 - y) <= wide
            }
    inside = range(canvas.size)
    return {t for t in found if t[0] in inside and t[1] in inside and not is_open(t, ways, half)}


def _ring(canvas: Canvas, zone: set[Tile]) -> set[cliffs.Cell]:
    """Return the cells at the rim of the hills. The edge of the map is no rim."""
    most = canvas.size // cliffs.PIECE
    inside = {(x, y) for x in range(most) for y in range(most) if (x * 3 + 1, y * 3 + 1) in zone}
    return {
        (x, y)
        for x, y in inside
        if any((x + dx, y + dy) not in inside and 0 <= x + dx < most and 0 <= y + dy < most for dx, dy in AROUND)
    }


def _rocks(canvas: Canvas, zone: set[Tile]) -> None:
    spots = sorted(zone)
    for _ in range(len(zone) // ROCK_EVERY):
        x, y = canvas.random.choice(spots)
        if canvas.free((x, y)) and all((x + dx, y + dy) in zone for dx, dy in AROUND):
            canvas.add(Kind.ROCK, x + 0.5, y + 0.5, margin=0)


def build(canvas: Canvas, passages: str) -> Feature:
    """Raise the hills and ring them with cliffs."""
    course = Course(canvas.size, borders(canvas), canvas.random.uniform(0, 6.283), canvas.random.uniform(34, 52))
    ways = openings(canvas, course, passages)
    half = _half(canvas, course)
    zone = _zone(canvas, course, half, ways)
    canvas.keep(zone, 2)
    _ = walled_in.lay(canvas, _ring(canvas, zone), lambda _: False)
    _rocks(canvas, zone)
    canvas.taken |= zone
    span = range(EDGE_BAND, canvas.size - EDGE_BAND)
    middle = frozenset((x, y) for x in span for y in span)
    cliffs.scatter(canvas, EDGE_CLIFFS[0] * 2, (3, EDGE_CLIFFS[1]), 30, middle | course.within(half + NEAR))
    return Feature(None, frozenset(zone), frozenset(course.within(half + NEAR)), hills=frozenset(zone))
