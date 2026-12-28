"""Draws what is not a resource group: clearings and ways, forests, ponds, the middle."""

import math
from collections.abc import Sequence

from crucible.field import Kind
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas
from crucible.maps.dials import Dials
from crucible.maps.seats import Seat
from crucible.maps.shapes import Blob, Point, Tile, turned, way

CLEARING, WALLED_CLEARING = 23, 27  # tiles of radius of a start in a closed map
ALLY_WIDTH, WAY_WIDTH = 16, 6
DUEL = 2  # players: their ways are the only ones, and bend far
TOWN = 10  # tiles around a Town Center that stay free of forest and water
MIDDLE_OPEN = 0.14  # part of the size around the middle without wild things: turned copies there form a rosette
MANY = 4  # with more players than this, ponds only near the starts


def _copies(canvas: Canvas, blob: Blob) -> list[Blob]:
    """Return the blob once per player, turned around the middle, so that what is wild is fair too."""
    count = len(canvas.seats)
    return [blob.around(canvas.size / 2, math.tau * n / count) for n in range(count)]


def _somewhere(canvas: Canvas, away: float, *, inner: float = 0) -> Point:
    """Return a point away from all starts, at least `inner` from the middle of the map."""
    middle = canvas.size / 2
    point = (middle, middle)
    for _ in range(60):
        point = (canvas.random.uniform(2, canvas.size - 2), canvas.random.uniform(2, canvas.size - 2))
        if math.dist(point, (middle, middle)) >= inner and all(
            math.dist(point, (s.x, s.y)) >= away for s in canvas.seats
        ):
            return point
    return (2.0, 2.0)


def pit_radius(canvas: Canvas, archetype: Archetype) -> float:
    """Return the radius of the pit in the middle, 0 for none."""
    return archetype.pit * canvas.size


def _ring_ways(canvas: Canvas, ways: int) -> list[Blob]:
    """Return the ways between each two neighbours on the ring. Teammates have one wide way."""
    seats, middle = canvas.seats, canvas.size / 2
    pairs: Sequence[tuple[Seat, Seat]] = list(zip(seats, (*seats[1:], seats[0]), strict=True))
    if len(seats) == DUEL:
        pairs = pairs[:1]
    found: list[Blob] = []
    bends = (0.0, 1.0, -1.0)[:ways]
    for one, other in pairs:
        ally = one.team == other.team
        centre = ((one.x + other.x) / 2, (one.y + other.y) / 2)
        if len(seats) == DUEL:
            out, far = turned((1, 0), one.angle + math.pi / 2), middle * 0.62
        else:
            length = math.dist(centre, (middle, middle)) or 1.0
            out, far = ((centre[0] - middle) / length, (centre[1] - middle) / length), 22.0
        for bend in (0.0,) if ally else bends:
            shift = far * bend
            if len(seats) > DUEL and bend > 0:  # outwards there is only so much map
                shift = min(far, middle - 6 - math.dist(centre, (middle, middle)))
            width = ALLY_WIDTH if ally else WAY_WIDTH
            found += way(canvas.random, (one.x, one.y), (other.x, other.y), (out[0] * shift, out[1] * shift), width)
    return found


def close(canvas: Canvas, *, walled: bool, ways: int) -> None:
    """Fill the map with forest, and cut out a clearing for each start and the ways between them."""
    size = canvas.size
    canvas.forest = {(x, y) for x in range(size) for y in range(size)}
    first = canvas.seats[0]
    radius = WALLED_CLEARING if walled else CLEARING
    parts = [Blob.of(canvas.random, (first.x, first.y), radius, rough=0.1)]
    for number in range(5):  # bays, so that a clearing is no circle
        x, y = turned((radius - 3, 0), math.tau * (number + canvas.random.random()) / 5)
        parts.append(Blob.of(canvas.random, (first.x + x, first.y + y), canvas.random.uniform(4, 8), rough=0.3))
    for seat in canvas.seats:
        for part in parts:
            turn = seat.angle - first.angle
            dx, dy = turned((part.x - first.x, part.y - first.y), turn)
            copy = Blob(seat.x + dx, seat.y + dy, part.radius, part.waves, part.seed, turn)
            canvas.forest -= set(copy.tiles(size))
    for blob in _ring_ways(canvas, ways):
        opened = set(blob.tiles(size))
        canvas.forest -= opened
        canvas.keep(opened, 0)


def _wild(canvas: Canvas, archetype: Archetype) -> float:
    """Return how far from the middle wild things begin."""
    return max(pit_radius(canvas, archetype) + 6, MIDDLE_OPEN * canvas.size if len(canvas.seats) > DUEL else 0)


def ponds(canvas: Canvas, archetype: Archetype) -> None:
    """Add small ponds near the starts, and on an open map with few players some further out."""
    further = not archetype.closed and len(canvas.seats) <= MANY
    for away, inner in ((17.0, 0.0), (32.0, _wild(canvas, archetype))) if further else ((17.0, 0.0),):
        first = canvas.seats[0]
        distance, angle = canvas.random.uniform(away, away + 3), canvas.random.uniform(0, math.tau)
        x, y = turned((distance, 0), angle)
        if inner:
            x, y = (
                value - centre
                for value, centre in zip(_somewhere(canvas, away, inner=inner), (first.x, first.y), strict=True)
            )
        pond = Blob.of(canvas.random, (first.x + x, first.y + y), canvas.random.uniform(2.5, 4))
        for copy in _copies(canvas, pond):
            shore = set(copy.tiles(canvas.size, grown=1.5))
            towns = any(math.dist(tile, (s.x, s.y)) < TOWN for tile in shore for s in canvas.seats)
            if towns or shore & (canvas.taken | canvas.kept):
                continue
            wet = {tile for tile in copy.tiles(canvas.size) if canvas.inside(tile)}
            canvas.water |= wet
            canvas.forest -= shore
            canvas.keep(shore, 0)


def _grow(canvas: Canvas, tiles: set[Tile]) -> None:
    canvas.forest |= tiles - canvas.kept - canvas.taken - canvas.water


def forests(canvas: Canvas, archetype: Archetype) -> None:
    """Grow the forests of an open map: some near each start, some wild, and a rim along the edge."""
    if archetype.closed:
        return
    for seat in canvas.seats:
        canvas.keep(Blob(seat.x, seat.y, TOWN, (), 0).tiles(canvas.size), 0)
    first = canvas.seats[0]
    for number in range(archetype.woodlines):
        angle = first.angle + math.tau * (number + canvas.random.uniform(0.15, 0.85)) / archetype.woodlines
        x, y = turned((canvas.random.uniform(17, 22), 0), angle)
        wood = Blob.of(canvas.random, (first.x + x, first.y + y), canvas.random.uniform(4.4, 5.6), rough=0.25)
        for seat in canvas.seats:  # turned around its own start, not the middle, to keep the distance
            dx, dy = turned((x, y), seat.angle - first.angle)
            turn = Blob(seat.x + dx, seat.y + dy, wood.radius, wood.waves, wood.seed, seat.angle - first.angle)
            _grow(canvas, set(turn.tiles(canvas.size)))
    inner = _wild(canvas, archetype)
    for _ in range(archetype.forests):
        wild = Blob.of(canvas.random, _somewhere(canvas, 32, inner=inner), canvas.random.uniform(3, 6.5), rough=0.3)
        for copy in _copies(canvas, wild):
            _grow(canvas, set(copy.tiles(canvas.size)))
    if archetype.rim:
        _rim(canvas, archetype.rim)


def _rim(canvas: Canvas, width: int) -> None:
    size = canvas.size
    bumps = [
        Blob.of(canvas.random, point, canvas.random.uniform(width - 2, width + 2), rough=0.3)
        for n in range(0, size + 1, 6)
        for point in ((n, 0), (n, size), (0, n), (size, n))
    ]
    for bump in bumps:
        _grow(canvas, set(bump.tiles(size)))


def _piles(canvas: Canvas, kind: Kind, count: int, centre: Point, spread: float) -> None:
    """Put a pile once per player, turned around the middle. A copy that does not fit ends the try."""
    for copy in _copies(canvas, Blob(centre[0], centre[1], spread, (), 0)):
        near = sorted(
            (t for t in Blob(copy.x, copy.y, spread + 3, (), 0).tiles(canvas.size) if canvas.free(t)),
            # A little unevenness, so that a pile is no diamond.
            key=lambda t: (math.dist((t[0] + 0.5, t[1] + 0.5), (copy.x, copy.y)) + (t[0] * 7 + t[1] * 13) % 5 / 4, t),
        )
        for x, y in near[:count]:
            canvas.add(kind, x + 0.5, y + 0.5, margin=2)


def middle(canvas: Canvas, archetype: Archetype, dials: Dials) -> None:
    """Fill the pit with what the dial says, and put stray piles into the open."""
    centre, radius = canvas.size / 2, pit_radius(canvas, archetype)
    if radius:
        turn = canvas.random.uniform(0, math.tau)

        def at(part: float, angle: float) -> Point:
            x, y = turned((part * radius, 0), turn + angle / len(canvas.seats))
            return centre + x, centre + y

        match dials["middle"]:
            case "gold":
                _piles(canvas, Kind.GOLD, 7, at(0.3, 0), 1.6)
                _piles(canvas, Kind.GOLD, 6, at(0.72, math.pi), 1.5)
                _piles(canvas, Kind.STONE, 4, at(0.7, 0), 1.2)
            case "wood":
                for copy in _copies(canvas, Blob.of(canvas.random, at(0.55, 0), radius * 0.34, rough=0.3)):
                    _grow(canvas, set(copy.tiles(canvas.size)))
                _piles(canvas, Kind.GOLD, 4, at(0.82, math.pi), 1.2)
            case _:
                _piles(canvas, Kind.DEER, 6, at(0.35, 0), 3)
                _piles(canvas, Kind.BOAR, 1, at(0.65, math.pi), 0.6)
                _piles(canvas, Kind.BOAR, 1, at(0.8, 0), 0.6)
    for _ in range(archetype.extra_piles):
        for kind in (Kind.GOLD, Kind.STONE):
            _piles(canvas, kind, 3, _somewhere(canvas, 34, inner=_wild(canvas, archetype)), 1.0)


def pockets(canvas: Canvas) -> None:
    """In a closed map, open a small place halfway along the ways and put something to fight for into it."""
    one, other = canvas.seats[0], canvas.seats[1]
    halfway = ((one.x + other.x) / 2, (one.y + other.y) / 2)
    hole = Blob.of(canvas.random, halfway, 7, rough=0.35)
    for copy in _copies(canvas, hole):
        canvas.forest -= set(copy.tiles(canvas.size))
    x, y = halfway
    _piles(canvas, Kind.GOLD, 4, (x - 3, y - 2), 1.2)
    _piles(canvas, Kind.STONE, 3, (x + 3, y + 2), 1.0)
