"""Draws one try of a map with levels, and says what is wrong with it."""

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass, replace

from crucible.field import Field, Kind, Thing
from crucible.maps import finish, groups, ponds, terrain, town, walls
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.check import problems
from crucible.maps.dials import Dials
from crucible.maps.land import (
    amounts,
    band,
    cliffs,
    hills,
    holdings,
    mountain,
    outskirts,
    passes,
    pit,
    pockets,
    rich_pit,
    start,
    woods,
)
from crucible.maps.land.check import feature_problems, share_problems
from crucible.maps.land.feature import Feature
from crucible.maps.land.levels import levels
from crucible.maps.land.turns import frame
from crucible.maps.seats import EDGE, SIZES, Seat, seats
from crucible.maps.shapes import turned
from crucible.maps.start import Needs
from crucible.sites import place
from crucible.sites.pick import picked

# Tiles from the middle to the ring of starts, as parts of the size: the game's Arabia (`Arabia.rms`, 2026-12-31).
RING = {120: 0.33, 144: 0.34, 168: 0.35, 200: 0.36, 220: 0.37}
EXIT = 36  # tiles from a Town Center up to which the way out of each gate stays clear
FOOD_NEEDED = 1550  # what a very low level still gives, and a normal opening needs
HILL_TILES = 180  # that one hill covers, about
# Tiles that each keeps from every Town Center. The game's are 16 for a single tree and 32 for a wolf.
TREES_AWAY, WOLVES_AWAY, CLIFFS_AWAY = (16,), (34, 32), 30


@dataclass(frozen=True)
class Drawn:
    """A try, with what its check has to know."""

    field: Field
    feature: Feature
    needs: Needs


def _needs(dials: Dials, given: tuple[int, int]) -> Needs:
    level = levels(dials)
    tables = amounts.GOLD[level["gold"]], amounts.STONE[level["stone"]]
    # What a player got elsewhere is not at his start.
    gold, stone = (min(t.at_home, sum(t.near) + t.far - less) for t, less in zip(tables, given, strict=True))
    # A quarter less: a mine in the middle of a pile is not reached before the others are gone.
    return Needs(gold=gold * 3 // 4, stone=stone * 3 // 4, food=FOOD_NEEDED)


def _feature(canvas: Canvas, archetype: Archetype, dials: Dials) -> Feature:
    if archetype.feature == "band":
        if dials["band"] == "cliffs":
            return hills.build(canvas, dials["passages"])
        if dials["band"] == "everything":
            return passes.build(canvas, dials)
        return band.build(canvas, dials["band"], dials["passages"])
    if archetype.feature == "centre":
        if dials["centre"] == "everything":
            return rich_pit.build(canvas, dials)
        return pit.build(canvas, archetype, dials["centre"], walled=dials["start"] != "open")
    return Feature()


def _towns(canvas: Canvas, dials: Dials, *, closed: bool) -> tuple[int, int]:
    """Put the towns and walls. Return the gold and stone that each player already got on the ways."""
    ring = walls.Shape.of(canvas.random)
    for seat in canvas.seats:
        town.put(canvas, seat)
        if dials["start"] != "open":
            walls.build(canvas, seat, dials["start"], ring)
    return terrain.pockets(canvas) if closed else (0, 0)


def _lanes(canvas: Canvas, seat: Seat, things: Sequence[Thing]) -> None:
    """Keep the way to what lies beyond a wall free of forest, or one player's walk is much longer than another's."""
    for thing in things:
        far = math.dist((thing.x, thing.y), (seat.x, seat.y))
        if far > walls.RADIUS:
            steps = range(int(far) + 1)
            dx, dy = (thing.x - seat.x) / far, (thing.y - seat.y) / far
            canvas.keep({(int(seat.x + dx * n), int(seat.y + dy * n)) for n in steps}, 1)


def _exits(canvas: Canvas, seat: Seat, turn: float) -> None:
    """Leave a way three tiles wide from the Town Center out through the gate ahead and those to the sides.

    Nothing is put there afterwards, so the walled can get out.
    """
    for side in (0, 1, -1):
        dx, dy = (round(v) for v in turned((1, 0), turn + side * math.pi / 2))
        for n in range(3, EXIT):
            x, y = int(seat.x) + dx * n, int(seat.y) + dy * n
            canvas.ways |= {(x + dy * aside, y + dx * aside) for aside in (-1, 0, 1)}


def _starts(canvas: Canvas, archetype: Archetype, dials: Dials, given: tuple[int, int], *, has_woods: bool) -> None:
    walled = dials["start"] != "open"
    wanted = start.groups(
        dials, pond=ponds.size(canvas.random, dials["ponds"]), woods=has_woods, closed=archetype.closed, given=given
    )
    reach = (terrain.WALLED_CLEARING if walled else terrain.CLEARING) - 4 if archetype.closed else start.REACH
    designs = groups.design(canvas, wanted, walled=walled, reach=reach)
    for seat in canvas.seats:
        turn = frame(seat, walled=walled)
        before = len(canvas.things)
        if walled:
            _exits(canvas, seat, turn)
        groups.stamp(canvas, seat, designs, turn)
        if walled:
            _lanes(canvas, seat, canvas.things[before:])


def _open_land(canvas: Canvas, archetype: Archetype, dials: Dials, feature: Feature, *, has_woods: bool) -> None:
    """Put what the game strews over an open map, around what the feature takes."""
    area = canvas.size**2 / 10_000
    many = round(canvas.random.randint(*amounts.CLIFFS) * canvas.size**2 / amounts.SMALLEST**2)
    cliffs.scatter(canvas, many, amounts.CLIFF_PIECES, CLIFFS_AWAY, feature.clear)
    outskirts.piles(canvas, archetype, dials)
    level = levels(dials)["wood"]
    if has_woods:
        woods.grow(canvas, archetype, level, feature.short, walled=dials["start"] != "open")
        outskirts.strew(canvas, Kind.TREE, round(amounts.STRAGGLERS[level] * area), TREES_AWAY)
    outskirts.strew(canvas, Kind.WOLF, round(amounts.WOLVES * area), WOLVES_AWAY)


def draw(rng: random.Random, archetype: Archetype, dials: Dials, teams: Sequence[int], *, has_woods: bool) -> Drawn:
    """Draw one try.

    Raises:
        NoPlaceError: something found no room.
    """
    size = SIZES[len(teams)]
    # Walls need the room behind them that the old maps keep.
    edge = EDGE if dials["start"] != "open" or archetype.closed else size // 2 - round(RING[size] * size)
    canvas = Canvas(rng, size, seats(rng, teams, edge), edge=edge)
    if archetype.closed:
        terrain.close(canvas, walled=dials["start"] != "open", ways=int(dials["ways"]))
    given = _towns(canvas, dials, closed=archetype.closed)
    feature = _feature(canvas, archetype, dials)
    # Turned down here, before the rest is drawn, a try costs next to nothing.
    spots = [(seat.x, seat.y) for seat in canvas.seats]
    if feature.kind and any(share_problems(spots, teams, feature.zone)):
        raise NoPlaceError
    _starts(canvas, archetype, dials, given, has_woods=has_woods)
    ponds.further_out(canvas, archetype, dials["ponds"])
    if not archetype.closed:
        _open_land(canvas, archetype, dials, feature, has_woods=has_woods)
    holdings.put(canvas, dials)
    outskirts.relics(canvas, dials["relics"])
    ponds.stock(canvas, dials["ponds"])
    share = amounts.HILLS * canvas.size**2 / HILL_TILES / len(canvas.seats)
    pockets.open_up(canvas, feature.zone)
    heights = finish.heights(canvas, replace(archetype, hills=0 if archetype.closed else max(1, round(share))))
    soil = finish.ground(canvas)
    soil, heights = mountain.raised(canvas, feature, soil, heights)
    for x, y in sorted(canvas.forest):
        canvas.add(Kind.TREE, x + 0.5, y + 0.5, margin=0)
    finish.decorate(canvas, soil)
    field = Field(canvas.size, tuple(canvas.things), soil, heights, tuple(teams), dials["biome"])
    sites = picked(canvas.random, dials["sites"], len(set(teams)))
    try:
        field = place.on(field, sites, turn=canvas.random.randrange(len(teams)))
    except place.NoSiteError as error:
        raise NoPlaceError from error
    return Drawn(field, feature, _needs(dials, given))


def wrong(drawn: Drawn, *, has_woods: bool) -> list[str]:
    """Return what is wrong with a try. An empty list means that it can be offered."""
    found = problems(drawn.field, woods=has_woods, needs=drawn.needs, apart=drawn.feature.zone)
    return found or list(feature_problems(drawn.field, drawn.feature))
