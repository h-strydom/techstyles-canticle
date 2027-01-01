"""The round middle of a Pit: mines, a wood or animals in a hollow, or a mountain of cliffs."""

import math

from crucible.field import Kind
from crucible.maps import terrain
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.land import amounts, cliffs
from crucible.maps.land.feature import Feature
from crucible.maps.shapes import Blob, Tile, turned, way

# For each player: what, how many, how far out as a part of the radius, at which part of his slice, and how wide.
# It is what the start does not get (normal less very low: 12 gold, 7 stone, 1400 food) and more on top, so that the
# middle is worth a fight: 21 gold, 14 stone, about 2400 food.
INSIDE = {
    "gold": ((Kind.GOLD, 7, 0.28, 0.0, 1.6), (Kind.GOLD, 7, 0.68, 0.5, 1.6), (Kind.GOLD, 7, 0.8, 0.0, 1.6)),
    "stone": ((Kind.STONE, 5, 0.28, 0.0, 1.4), (Kind.STONE, 5, 0.68, 0.5, 1.4), (Kind.STONE, 4, 0.8, 0.0, 1.2)),
    "animals": (
        (Kind.DEER, 5, 0.3, 0.0, 2.5),
        (Kind.DEER, 5, 0.72, 0.5, 2.5),
        (Kind.BOAR, 1, 0.55, 0.0, 0.6),
        (Kind.BOAR, 1, 0.55, 0.3, 0.6),
        (Kind.BOAR, 1, 0.8, 0.8, 0.6),
    ),
}
HELD = {"gold": Kind.GOLD, "stone": Kind.STONE, "animals": Kind.DEER, "wood": Kind.TREE}
ROCK_EVERY = 25  # tiles of a mountain with one rock on them
NO_CLIFF = 12  # tiles from the rim of the middle without loose cliffs
CORNERS = 28  # points that the ring of a mountain goes through
TWO = 2  # neighbours that each piece of a closed ring has
WIDER = 1.2  # than a round wood would be, for what the paths and clearings take out
PATH_WIDTH = 5.0
WALL_ROOM = 27  # tiles from a Town Center that its wall and the way around it take
MANY = 6
EVEN = 8.0  # tiles that the wood may be further from one start than from another


def radius(canvas: Canvas, archetype: Archetype) -> float:
    """Return the radius of the middle."""
    return terrain.pit_radius(canvas, archetype)


def _around(canvas: Canvas, far: float) -> frozenset[Tile]:
    """Return the tiles near the middle, where no loose cliff is put."""
    middle = canvas.size / 2
    return frozenset(Blob(middle, middle, far + NO_CLIFF, (), 0).tiles(canvas.size))


def _ring(canvas: Canvas, far: float) -> set[cliffs.Cell]:
    """Return the places of a closed cliff around the middle, bulging here and narrow there."""
    middle = canvas.size / 2
    waves = [(n, canvas.random.uniform(0.05, 0.13), canvas.random.uniform(0, math.tau)) for n in (2, 3, 5)]
    points: list[tuple[float, float]] = []
    for number in range(CORNERS):
        angle = math.tau * number / CORNERS
        out = far * (1 + sum(high * math.sin(n * angle + at) for n, high, at in waves))
        x, y = turned((out, 0), angle)
        points.append((middle + x, middle + y))
    cells = set(cliffs.line([*points, points[0]]))
    while loose := {c for c in cells if sum((c[0] + dx, c[1] + dy) in cells for dx, dy in cliffs.SIDES) < TWO}:
        cells -= loose
    return cells


def _mountain(canvas: Canvas, far: float) -> Feature:
    middle = canvas.size / 2
    cliffs.build(canvas, _ring(canvas, far))
    inside = frozenset(Blob(middle, middle, far, (), 0).tiles(canvas.size))
    canvas.keep(inside, 0)
    for _ in range(len(inside) // ROCK_EVERY):
        x, y = canvas.random.choice(sorted(inside))
        if canvas.free((x, y)) and math.dist((x, y), (middle, middle)) < far - 7:
            canvas.add(Kind.ROCK, x + 0.5, y + 0.5, margin=0)
    canvas.taken |= inside
    return Feature(None, inside, _around(canvas, far), peak=inside)


def _evened(canvas: Canvas, wood: set[Tile]) -> set[Tile]:
    """Cut the wood back where it comes closer to one start than to another, so that no one has it at his door."""
    nearest = [min(math.dist((x + 0.5, y + 0.5), (s.x, s.y)) for x, y in wood) for s in canvas.seats]
    least = max(nearest) - EVEN
    return {(x, y) for x, y in wood if all(math.dist((x + 0.5, y + 0.5), (s.x, s.y)) >= least for s in canvas.seats)}


def _wood(canvas: Canvas, most: float) -> Feature:
    """Grow a ragged wood with a clearing in its middle, and paths that lead in, alike for all sides."""
    middle, players = canvas.size / 2, len(canvas.seats)
    wanted = math.sqrt(amounts.HELD_WOOD * players / math.pi) * WIDER
    out = min(most, wanted)
    wood = set(Blob.of(canvas.random, (middle, middle), out, rough=0.2).tiles(canvas.size))
    # With many players every second side has a path of its own.
    paths = players // 2 if players >= MANY and not players % 2 else players
    first = canvas.seats[0].angle + canvas.random.uniform(0.2, 0.8)
    opened = set(Blob.of(canvas.random, (middle, middle), max(6.0, out * 0.25), rough=0.3).tiles(canvas.size))
    for number in range(paths):
        # Each way in is its own: turned copies of one would draw a pinwheel.
        angle = first + math.tau * (number + canvas.random.uniform(-0.18, 0.18)) / paths
        bulge = Blob.of(canvas.random, (middle + out, middle), out * canvas.random.uniform(0.14, 0.28), rough=0.4)
        wood |= set(bulge.around(middle, angle + canvas.random.uniform(0.8, 1.8)).tiles(canvas.size))
        dx, dy = turned((out * canvas.random.uniform(0.4, 0.7), 0), canvas.random.uniform(0.3, 0.8))
        hole = Blob.of(canvas.random, (middle + dx, middle + dy), canvas.random.uniform(3.0, 5.0), rough=0.4)
        bend = (0.0, canvas.random.uniform(-9, 9))
        for part in (hole, *way(canvas.random, (middle, middle), (middle + out * 1.4, middle), bend, PATH_WIDTH)):
            opened |= set(part.around(middle, angle).tiles(canvas.size))
    held = _evened(canvas, wood - opened - canvas.taken - canvas.kept)
    # What walls leave no room for in the middle grows elsewhere, as forest like any other.
    short = max(0, amounts.HELD_WOOD * players - len(held)) if out < wanted else 0
    canvas.forest |= held
    canvas.keep(opened, 0)
    canvas.taken |= opened
    return Feature(Kind.TREE, frozenset(held), _around(canvas, out), short)


def _most(canvas: Canvas, *, walled: bool) -> float:
    """Return how far a mountain or a wood may reach from the middle: in a duel the walls come close."""
    if not walled:
        return math.inf
    middle = canvas.size / 2
    return min(math.dist((s.x, s.y), (middle, middle)) for s in canvas.seats) - WALL_ROOM


def build(canvas: Canvas, archetype: Archetype, centre: str, *, walled: bool) -> Feature:
    """Fill the middle. A hollow is dug first, so that the starts keep out of it."""
    middle, far = canvas.size / 2, radius(canvas, archetype)
    if centre == "mountain":
        return _mountain(canvas, min(far, _most(canvas, walled=walled)))
    terrain.dig_pit(canvas, archetype)
    zone: set[Tile] = set(canvas.pit)
    if centre == "wood":
        return _wood(canvas, _most(canvas, walled=walled))
    turn = canvas.random.uniform(0, math.tau)
    for kind, count, part, slice_, spread in INSIDE[centre]:
        x, y = turned((part * far, 0), turn + math.tau * slice_ / len(canvas.seats))
        if not terrain.piles(canvas, kind, count, (middle + x, middle + y), spread):
            raise NoPlaceError
    return Feature(HELD[centre], frozenset(zone), _around(canvas, far))
