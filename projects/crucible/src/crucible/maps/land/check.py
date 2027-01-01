"""The part of the check that a feature adds. That every enemy can be reached on foot holds for all maps, but
those let a way lead through mines; here it may not.
"""

import math
from collections.abc import Collection, Iterator, Sequence

from crucible.field import BLOCKS, GATES, WALLS, Field, Kind
from crucible.maps.check_ways import FRONT, around
from crucible.maps.land.feature import Feature
from crucible.maps.shapes import Point, Tile
from crucible.maps.walk import beside, reachable

NO_CLOSER = 14  # tiles from a Town Center that nothing of the feature comes
UNFAIR = 10.0  # tiles that the way to the feature may differ between two players
HOME, OUT = 8, 31  # tiles from a Town Center: at home, and well beyond its wall
SHARE = 5  # pieces of what the feature holds for each player, at least


def _walkable(field: Field) -> Iterator[str]:
    gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
    players = field.players()
    here = reachable(field.size, field.blocked() - gates, around(field.start(players[0])))
    if any(here.isdisjoint(around(field.start(player))) for player in players[1:]):
        yield "An enemy can only be reached by cutting or mining a way."


def _held(field: Field, feature: Feature) -> list[Tile]:
    """Return the tiles of what the feature holds."""
    found = ((int(t.x), int(t.y)) for t in field.things if t.kind is feature.kind)
    return [tile for tile in found if tile in feature.zone]


def share_problems(starts: Sequence[Point], teams: Sequence[int], held: Collection[Tile]) -> Iterator[str]:
    """Say whether the feature lies at a start, or much further from one player than from another."""
    ways = [min(math.dist((x + 0.5, y + 0.5), start) for x, y in held) for start in starts]
    if min(ways) < NO_CLOSER:
        yield "The feature lies at a start."
    enemy = [
        min(math.dist(a, b) for b, other in zip(starts, teams, strict=True) if other != team)
        for a, team in zip(starts, teams, strict=True)
    ]
    # Those in the middle of a team are further from the feature by the nature of teams.
    front = [way for way, far in zip(ways, enemy, strict=True) if far <= FRONT * min(enemy)]
    if max(front) - min(front) > UNFAIR:
        yield f"The feature is {min(front):.0f} tiles away for one player and {max(front):.0f} for another."


def _ways_out(field: Field) -> Iterator[str]:
    """Where there are walls, a column three wide gets from each start to the open land."""
    if not any(t.kind in WALLS for t in field.things):
        return
    blocked = {tile for t in field.things if t.kind in BLOCKS and t.kind not in GATES for tile in t.tiles()}
    # Where a square of three by three fits, seen from its middle.
    wide = {(x + dx, y + dy) for x, y in blocked for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    here: set[Tile] = set()
    for player in field.players():
        start = field.start(player)
        steps = range(-HOME, HOME + 1)
        home = [(int(start.x) + dx, int(start.y) + dy) for dx in steps for dy in steps]
        if here.isdisjoint(home):  # starts that share their land need not be walked once for each
            here = reachable(field.size, wide, home)
        if not any(math.dist(tile, (start.x, start.y)) > OUT for tile in here):
            yield f"The way out of the walls of player {player} is narrower than 3 tiles."


def feature_problems(field: Field, feature: Feature) -> Iterator[str]:
    """Return what is wrong with the feature of a map, and with the ways out of its walls."""
    yield from _walkable(field)
    yield from _ways_out(field)
    if feature.kind is None:
        return
    held = _held(field, feature)
    if len(held) < SHARE * len(field.players()):
        yield "The feature holds too little."
        return
    if feature.kind is not Kind.TREE:
        gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
        here = reachable(field.size, field.blocked() - gates, around(field.start(field.players()[0])))
        if not any(tile in here for one in held for tile in (one, *beside(one))):
            yield "What the feature holds cannot be reached."
    players = field.players()
    starts = [(field.start(player).x, field.start(player).y) for player in players]
    yield from share_problems(starts, field.teams or players, held)
