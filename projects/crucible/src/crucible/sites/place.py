"""Puts sites onto a finished map, fair on foot. Nothing of the map moves.

The monument stands as near the middle as it is about as far for every side. Ruins stand in a ring, one between two
neighbouring players of different sides, about as far from both, and all about as far as each other. So everybody
has two near. With two sides there is room for one or two.
"""

import math
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from crucible.field import BLOCKS, DECORATION, GATES, Field, Kind, Thing
from crucible.maps.shapes import Point, Tile
from crucible.maps.walk import beside
from crucible.sites.data import SITES
from crucible.sites.walks import NEVER, SIDE, Ground

UNFAIR = 10  # tiles on foot that a site may be further for one than for another
AWAY = 30  # tiles on foot from every start, so that no site is a gift
APART = 8  # tiles east or south between two sites: the areas are squares, and no soldier may stand in two
ROOM = 1  # tiles around a site with nothing on them
EDGE = 8
TWO_SIDES = 2


class NoSiteError(Exception):
    """This map has no place that is fair for a site."""


@dataclass(frozen=True)
class _Map:
    size: int
    ground: Ground
    open: tuple[Tile, ...]  # where a site fits
    walks: tuple[list[int], ...]  # of each player
    teams: tuple[int, ...]
    starts: tuple[Point, ...]

    def ways(self, tile: Tile) -> tuple[float, ...] | None:
        """Return how far each player is from a site here, or nothing where one cannot get or it is a gift."""
        at = self.ground.index(tile)
        found = tuple(walk[at] for walk in self.walks)
        if max(found) >= NEVER or min(found) < AWAY * SIDE:
            return None
        return tuple(way / SIDE for way in found)

    def sides(self, ways: tuple[float, ...]) -> list[float]:
        """Return how far the nearest player of each side is."""
        return [min(w for w, team in zip(ways, self.teams, strict=True) if team == side) for side in set(self.teams)]


def _fitting(size: int, used: set[Tile]) -> Iterator[Tile]:
    """Give the corners of all places of two by two with free room around."""
    reach = range(-ROOM, 2 + ROOM)
    near_used = {(x - dx, y - dy) for x, y in used for dx in reach for dy in reach}
    for x in range(EDGE, size - EDGE):
        for y in range(EDGE, size - EDGE):
            if (x, y) not in near_used:
                yield x, y


def _read(field: Field) -> _Map:
    blocked = {tile for t in field.things if t.kind in BLOCKS and t.kind not in GATES for tile in t.tiles()}
    ground = Ground(field.size, blocked | field.water())
    # Grass and ferns are no hindrance: what stands under a site is taken away.
    used = {tile for t in field.things if t.kind not in DECORATION for tile in t.tiles()} | field.water()
    players = field.players()
    starts = [field.start(player) for player in players]
    walks = tuple(ground.walk([way for tile in start.tiles() for way in beside(tile)]) for start in starts)
    teams = field.teams or players
    return _Map(
        field.size, ground, tuple(_fitting(field.size, used)), walks, tuple(teams), tuple((s.x, s.y) for s in starts)
    )


def _clear(tile: Tile, taken: Sequence[Tile]) -> bool:
    return all(max(abs(tile[0] - other[0]), abs(tile[1] - other[1])) >= APART for other in taken)


def _monument(found: _Map, taken: Sequence[Tile]) -> Tile:
    middle, best = found.size / 2 - 1, None
    for tile in found.open:
        ways = found.ways(tile)
        if ways is None or not _clear(tile, taken):
            continue
        sides = found.sides(ways)
        if max(sides) - min(sides) <= UNFAIR:
            score = (math.dist(tile, (middle, middle)), tile)
            best = score if best is None else min(best, score)
    if best is None:
        raise NoSiteError("No open place near the middle is about as far for each side.")
    return best[1]


def _borders(found: _Map) -> list[tuple[int, int]]:
    """Return the neighbours of different sides, going around the middle."""
    middle = found.size / 2
    ring = sorted(range(len(found.teams)), key=lambda n: math.atan2(*(v - middle for v in found.starts[n][::-1])))
    pairs = zip(ring, [*ring[1:], ring[0]], strict=True)
    return [(a, b) for a, b in pairs if found.teams[a] != found.teams[b]]


def _on_the_ring(found: _Map, one: int, other: int) -> Point:
    """Return the point halfway around from one start to its neighbour, as far out as they are."""
    middle = found.size / 2
    a, b = found.starts[one], found.starts[other]
    first = math.atan2(a[1] - middle, a[0] - middle)
    angle = first + ((math.atan2(b[1] - middle, b[0] - middle) - first) % math.tau) / 2
    out = (math.dist(a, (middle, middle)) + math.dist(b, (middle, middle))) / 2
    return middle + out * math.cos(angle) - 1, middle + out * math.sin(angle) - 1


def _between(found: _Map, pair: tuple[int, int], taken: Sequence[Tile]) -> list[tuple[float, float, Tile]]:
    """Return the fair places between two neighbours: how far from midway, how far to walk, and where."""
    one, other = pair
    midway = _on_the_ring(found, one, other)
    two = len(set(found.teams)) == TWO_SIDES
    fair: list[tuple[float, float, Tile]] = []
    for tile in found.open:
        ways = found.ways(tile)
        if ways is None or not _clear(tile, taken) or abs(ways[one] - ways[other]) > UNFAIR:
            continue
        near = max(ways[one], ways[other])
        sides = found.sides(ways) if two else [near]
        # Nobody else is nearer than the two, or it is not between them.
        if max(sides) - min(sides) <= UNFAIR and min(ways) >= min(ways[one], ways[other]) - UNFAIR:
            fair.append((math.dist(tile, midway), near, tile))
    if not fair:
        raise NoSiteError("No open place is about as far from two neighbours.")
    return sorted(fair)


def _ruins(found: _Map, count: int, taken: list[Tile], turn: int) -> list[Tile]:
    borders = _borders(found)
    if count > len(borders):
        raise NoSiteError(f"This map has room for {len(borders)} ruins between its players.")
    first = turn % len(borders)
    chosen = (borders[first:] + borders[:first])[:count]
    fair = [_between(found, pair, taken) for pair in chosen]
    # All about as far as the one that has to be furthest.
    far = max(places[0][1] for places in fair)
    spots: list[Tile] = []
    for places in fair:
        spot = next((t for _, near, t in places if abs(near - far) <= UNFAIR and _clear(t, [*taken, *spots])), None)
        if spot is None:
            raise NoSiteError("The ruins cannot all be about as far from their neighbours.")
        spots.append(spot)
    return spots


def on(field: Field, sites: Sequence[int], turn: int = 0) -> Field:
    """Return the map with the sites on it. `sites` are numbers in `data.SITES`, and each thing says which by `frame`.

    `turn` says where on the ring the first ruin stands, which matters where there are fewer ruins than neighbours.

    Raises:
        NoSiteError: there is no fair place.
    """
    if not sites:
        return field
    found = _read(field)
    taken: list[Tile] = []
    spots: dict[int, Tile] = {}
    for place, number in enumerate(sites):
        if SITES[number].monument:
            spots[place] = _monument(found, taken)
            taken.append(spots[place])
    ruins = [place for place, number in enumerate(sites) if not SITES[number].monument]
    if ruins:
        spots |= dict(zip(ruins, _ruins(found, len(ruins), taken, turn), strict=True))
    things = [Thing(Kind.SITE, spots[n][0] + 1, spots[n][1] + 1, frame=number) for n, number in enumerate(sites)]
    under = {tile for thing in things for tile in thing.tiles()}
    kept = (t for t in field.things if t.kind not in DECORATION or under.isdisjoint(t.tiles()))
    return replace(field, things=(*kept, *things))
