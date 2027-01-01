"""What a start can already hold: defences and buildings, the same for all players, each level on the one below.

A building takes a place with a free tile all around, so that it stands in nobody's way and shuts nothing in. A
drop-off site stands at its resource.
"""

import math
from collections.abc import Callable

from crucible.field import Kind, Thing
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.dials import Dial, Dials
from crucible.maps.seats import Seat
from crucible.maps.shapes import Point, Tile, turned

DEFENCE = Dial(
    "defence", {"none": "", "outposts": "Outposts", "towers": "Towers", "castle": "Castle"}, "none", (6, 2, 1, 1)
)
DEVELOPED = Dial(
    "developed",
    {"none": "", "camps": "Drop-off sites", "military": "Military buildings", "town": "Second Town Center"},
    "none",
    (6, 2, 1, 1),
)
# Where a building stands: tiles from the Town Center, and the turn away from the way to the middle.
Post = tuple[Kind, float, float]
DEFENCES: dict[str, tuple[Post, ...]] = {
    "castle": ((Kind.CASTLE, 12, 0.0),),
    "towers": ((Kind.TOWER, 12, 0.9), (Kind.TOWER, 12, -0.9)),
    "outposts": ((Kind.OUTPOST, 16, 0.35), (Kind.OUTPOST, 16, -0.35)),
}
BUILDINGS: dict[str, tuple[Post, ...]] = {
    "town": ((Kind.TOWN_CENTER, 14, math.pi * 0.8),),
    "military": ((Kind.BARRACKS, 10, 1.6), (Kind.ARCHERY_RANGE, 10, -1.6), (Kind.STABLE, 11, math.pi)),
}
# Each drop-off site and what it stands at.
CAMPS = (
    (Kind.LUMBER_CAMP, Kind.TREE),
    (Kind.MINING_CAMP, Kind.GOLD),
    (Kind.MINING_CAMP, Kind.STONE),
    (Kind.MILL, Kind.BERRIES),
)
WALLED, OPEN = 17.0, 24.0  # tiles from the Town Center that a building may stand
SEARCH = 14  # tiles around the wanted place that are tried
CLUMP = 5  # trees around a tree, from which on it is part of a forest and no lone tree


def _centre(tile: Tile, kind: Kind) -> Point:
    """Return where the middle of a building lies that begins near this tile."""
    half = Thing(kind, 0, 0).half()
    return tile[0] + half % 1, tile[1] + half % 1


def _fits(canvas: Canvas, thing: Thing) -> bool:
    own = set(thing.tiles())
    around = {(x + dx, y + dy) for x, y in own for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - own
    # The free ring may lie on a way, which is there to be walked on.
    return all(map(canvas.free, own)) and all(tile in canvas.ways or canvas.free(tile) for tile in around)


def _build(canvas: Canvas, seat: Seat, kind: Kind, wanted: Point, reach: float) -> None:
    """Put a building as near to a point as it fits, no further from the Town Center than `reach`."""
    steps = range(-SEARCH, SEARCH + 1)
    tiles = [(int(wanted[0]) + dx, int(wanted[1]) + dy) for dx in steps for dy in steps]
    spots = sorted((math.dist(_centre(t, kind), wanted), t) for t in tiles)
    for _, tile in spots:
        x, y = _centre(tile, kind)
        thing = Thing(kind, x, y, seat.player)
        if math.dist((x, y), (seat.x, seat.y)) <= reach and _fits(canvas, thing):
            canvas.put(thing, margin=2)
            canvas.flat |= {(a + dx, b + dy) for a, b in thing.tiles() for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            return
    raise NoPlaceError


def _trees(canvas: Canvas) -> set[Tile]:
    """Return the trees that stand in a clump."""
    trees = canvas.forest | {(int(t.x), int(t.y)) for t in canvas.things if t.kind is Kind.TREE}
    around = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
    return {(x, y) for x, y in trees if sum((x + dx, y + dy) in trees for dx, dy in around) >= CLUMP}


def _camps(canvas: Canvas, seat: Seat, reach: float, amounts_of: Callable[[Kind], list[Point]]) -> None:
    for camp, resource in CAMPS:
        found = amounts_of(resource)
        if found:  # a map without trees has no Lumber Camp, for anyone
            at = min(found, key=lambda p: (math.dist(p, (seat.x, seat.y)), p))
            _build(canvas, seat, camp, at, reach + 2)


def put(canvas: Canvas, dials: Dials) -> None:
    """Give every player what the dials ask for.

    Raises:
        NoPlaceError: something found no room.
    """
    defence, developed = list(DEFENCE.choices), list(DEVELOPED.choices)
    held = defence.index(dials["defence"])
    built = developed.index(dials["developed"])
    reach = WALLED if dials["start"] != "open" else OPEN
    clumps = _trees(canvas) if built else set[Tile]()

    def places(kind: Kind) -> list[Point]:
        if kind is Kind.TREE:
            return [(x + 0.5, y + 0.5) for x, y in clumps]
        return [(t.x, t.y) for t in canvas.things if t.kind is kind]

    # The largest first, so that the small ones fill what is left.
    posts = [post for name in ("town", "military") if built >= developed.index(name) for post in BUILDINGS[name]]
    posts[1:1] = [post for name in ("castle",) if held >= defence.index(name) for post in DEFENCES[name]]
    posts += [post for name in ("towers", "outposts") if held >= defence.index(name) for post in DEFENCES[name]]
    for seat in canvas.seats:
        if built:
            _camps(canvas, seat, reach, places)
        for kind, away, turn in posts:
            x, y = turned((min(away, reach - 2), 0), seat.facing + turn)
            _build(canvas, seat, kind, (seat.x + x, seat.y + y), reach)
