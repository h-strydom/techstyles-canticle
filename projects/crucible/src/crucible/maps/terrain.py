"""Draws what is not a resource group: clearings and ways, forests, ponds, the middle."""

import math
from collections.abc import Sequence

from crucible.field import Kind
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.dials import Dials
from crucible.maps.seats import Seat
from crucible.maps.shapes import Blob, Point, Tile, turned, way
from crucible.maps.sides import halfway, heart, line, sides

CLEARING, WALLED_CLEARING = 23, 27  # tiles of radius of a start in a closed map
OPENING = (14, 17)  # tiles to each side of the line between two allies
ALLY_WIDTH, WAY_WIDTH = 12, 6
DUEL = 2  # players: their ways are the only ones, and bend far
ENDS = 2  # tunnels between two sides, one at each of their ends and none through the middle
POCKET = 25  # tiles from a start toward the middle, where no tunnel leads past each player
TOWN = 10  # tiles around a Town Center that stay free of forest and water
MIDDLE_OPEN = 0.14  # part of the size around the middle without wild things: turned copies there form a rosette
# Gold and stone for each player, halfway along a way of a closed map, and in each stray pile of an open one.
POCKETS = {"few": (2, 1), "usual": (4, 3), "rich": (7, 5)}
STRAY = {"few": 0, "usual": 3, "rich": 5}
MANY = 4  # with more players than this, ponds only near the starts


def copies(canvas: Canvas, blob: Blob) -> list[Blob]:
    """Return the blob once per player, turned around the middle, so that what is wild is fair too."""
    count = len(canvas.seats)
    return [blob.around(canvas.size / 2, math.tau * n / count) for n in range(count)]


def somewhere(canvas: Canvas, away: float, *, inner: float = 0) -> Point:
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


def _outwards(canvas: Canvas, one: Seat, other: Seat) -> tuple[Point, float]:
    """Return the direction in which the ways between two neighbours bend, and how far."""
    middle = canvas.size / 2
    if len(canvas.seats) == DUEL:
        return turned((1, 0), one.angle + math.pi / 2), middle * 0.62
    centre = halfway(one, other)
    length = math.dist(centre, (middle, middle)) or 1.0
    return ((centre[0] - middle) / length, (centre[1] - middle) / length), 22.0


def _tunnels(canvas: Canvas, one: Seat, other: Seat, ways: int) -> list[Blob]:
    """Return the tunnels between two neighbours on the ring."""
    middle = canvas.size / 2
    out, far = _outwards(canvas, one, other)
    found: list[Blob] = []
    for bend in (0.0, 1.0, -1.0)[:ways]:
        shift = far * bend
        if len(canvas.seats) > DUEL and bend > 0:  # outwards there is only so much map
            shift = min(far, middle - 6 - math.dist(halfway(one, other), (middle, middle)))
        width = ALLY_WIDTH if one.team == other.team and not bend else WAY_WIDTH  # the straight way of allies is wide
        found += way(canvas.random, (one.x, one.y), (other.x, other.y), (out[0] * shift, out[1] * shift), width)
    return found


def _ring(canvas: Canvas) -> Sequence[tuple[Seat, Seat]]:
    """Return the neighbours on the ring."""
    seats = canvas.seats
    return list(zip(seats, (*seats[1:], seats[0]), strict=True))[: 1 if len(seats) == DUEL else None]


def _ring_ways(canvas: Canvas, ways: int) -> list[Blob]:
    """Return the ways between each two neighbours."""
    return [blob for one, other in _ring(canvas) for blob in _tunnels(canvas, one, other, ways)]


def _joined_ways(canvas: Canvas, ways: int) -> list[Blob]:
    """Return what joins the clearings: a large opening between allies, and tunnels from side to side.

    Between two sides with allies, `ways` counts all tunnels: one through the middle of the map, two at the ends of
    the sides, or both. Elsewhere it counts those between each two neighbours.
    """
    seats, teams = canvas.seats, sides(canvas.seats)
    two = len(teams) == DUEL < len(seats)
    found: list[Blob] = []
    for one, other in _ring(canvas):
        if one.team == other.team:
            found += [
                Blob.of(canvas.random, at, canvas.random.uniform(*OPENING), rough=0.1) for at in line([one, other])
            ]
        elif not two:
            found += _tunnels(canvas, one, other, ways)
        elif ways > 1:
            found += _tunnels(canvas, one, other, 1)
    if two and ways != ENDS:
        found += way(canvas.random, heart(teams[0]), heart(teams[1]), (0, 0), WAY_WIDTH)
    return found


def close(canvas: Canvas, *, walled: bool, ways: int, joined: bool = False) -> None:
    """Fill the map with forest, and cut out a clearing for each start and the ways between them.

    `joined` gives allies one large opening. The kinds with levels do not have it yet: their sites need a place there.
    """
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
    for blob in _joined_ways(canvas, ways) if joined else _ring_ways(canvas, ways):
        opened = set(blob.tiles(size))
        canvas.forest -= opened
        canvas.keep(opened, 0)


def wild_from(canvas: Canvas, archetype: Archetype) -> float:
    """Return how far from the middle wild things begin."""
    return max(pit_radius(canvas, archetype) + 6, MIDDLE_OPEN * canvas.size if len(canvas.seats) > DUEL else 0)


def grow(canvas: Canvas, tiles: set[Tile]) -> None:
    canvas.forest |= tiles - canvas.kept - canvas.taken - canvas.water - canvas.ways


def forests(canvas: Canvas, archetype: Archetype, *, woods: bool = True) -> None:
    """Grow the forests of an open map: some near each start, some wild, and a rim along the edge."""
    if archetype.closed or not woods:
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
            grow(canvas, set(turn.tiles(canvas.size)))
    inner = wild_from(canvas, archetype)
    for _ in range(archetype.forests):
        wild = Blob.of(canvas.random, somewhere(canvas, 32, inner=inner), canvas.random.uniform(3, 6.5), rough=0.3)
        for copy in copies(canvas, wild):
            grow(canvas, set(copy.tiles(canvas.size)))
    if canvas.rim:
        span = range(canvas.size)
        grow(canvas, {(x, y) for x in span for y in span if canvas.rim.covers((x, y))})


def piles(canvas: Canvas, kind: Kind, count: int, centre: Point, spread: float) -> bool:
    """Put a pile once per player, turned around the middle: all of them, or none where one does not fit."""
    found: list[list[Tile]] = []
    used: set[Tile] = set()
    for copy in copies(canvas, Blob(centre[0], centre[1], spread, (), 0)):
        near = sorted(
            (t for t in Blob(copy.x, copy.y, spread + 3, (), 0).tiles(canvas.size) if canvas.free(t) and t not in used),
            # A little unevenness, so that a pile is no diamond.
            key=lambda t: (
                round(math.dist((t[0] + 0.5, t[1] + 0.5), (copy.x, copy.y)), 6) + (t[0] * 7 + t[1] * 13) % 5 / 4,
                t,
            ),
        )
        if len(near) < count:
            return False
        found.append(near[:count])
        used |= set(near[:count])
    for x, y in (tile for pile in found for tile in pile):
        canvas.add(kind, x + 0.5, y + 0.5, margin=2)
    return True


def _in_the_pit(canvas: Canvas, kind: Kind, count: int, centre: Point, spread: float) -> None:
    if not piles(canvas, kind, count, centre, spread):
        raise NoPlaceError


def _stray(canvas: Canvas, archetype: Archetype, kind: Kind, count: int) -> None:
    """Put a small pile per player somewhere in the open."""
    for _ in range(20):
        if piles(canvas, kind, count, somewhere(canvas, 34, inner=wild_from(canvas, archetype)), 1.0):
            return
    raise NoPlaceError


def dig_pit(canvas: Canvas, archetype: Archetype) -> None:
    """Choose the tiles of the pit in the middle, if the map has one."""
    radius, centre = pit_radius(canvas, archetype), canvas.size / 2
    if radius:
        canvas.pit = set(Blob.of(canvas.random, (centre, centre), radius, rough=0.17).tiles(canvas.size))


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
                more = {"few": -4, "usual": 0, "rich": 4}[dials["mines"]]
                _in_the_pit(canvas, Kind.GOLD, 7 + more, at(0.3, 0), 1.6)
                _in_the_pit(canvas, Kind.GOLD, 6 + more, at(0.72, math.pi), 1.5)
                _in_the_pit(canvas, Kind.STONE, 4 + more // 2, at(0.7, 0), 1.2)
            case "wood":
                for copy in copies(canvas, Blob.of(canvas.random, at(0.55, 0), radius * 0.34, rough=0.3)):
                    grow(canvas, set(copy.tiles(canvas.size)))
                _in_the_pit(canvas, Kind.GOLD, 4, at(0.82, math.pi), 1.2)
            case _:
                _in_the_pit(canvas, Kind.DEER, 6, at(0.35, 0), 3)
                _in_the_pit(canvas, Kind.BOAR, 1, at(0.65, math.pi), 0.6)
                _in_the_pit(canvas, Kind.BOAR, 1, at(0.8, 0), 0.6)
    count = STRAY[dials["mines"]]
    for _ in range(archetype.extra_piles if count else 0):
        for kind in (Kind.GOLD, Kind.STONE):
            _stray(canvas, archetype, kind, count)


def pockets(canvas: Canvas, mines: str = "usual", ways: int = ENDS) -> tuple[int, int]:
    """In a closed map, open a small place halfway along the ways and put something to fight for into it.

    Where the one tunnel between two sides is through the middle, the place is at the edge of each clearing instead.

    Return the gold and the stone that each player got there.
    """
    one, other = canvas.seats[0], canvas.seats[1]
    place = halfway(one, other)
    if ways == 1 and len(sides(canvas.seats)) == DUEL < len(canvas.seats):
        ahead = turned((POCKET, 0), one.facing)
        place = (one.x + ahead[0], one.y + ahead[1])
    hole = Blob.of(canvas.random, place, 7, rough=0.35)
    for copy in copies(canvas, hole):
        canvas.forest -= set(copy.tiles(canvas.size))
    x, y = place
    most_gold, most_stone = POCKETS[mines]
    gold = piles(canvas, Kind.GOLD, most_gold, (x - 3, y - 2), 1.2)
    stone = piles(canvas, Kind.STONE, most_stone, (x + 3, y + 2), 1.0)
    return most_gold if gold else 0, most_stone if stone else 0
