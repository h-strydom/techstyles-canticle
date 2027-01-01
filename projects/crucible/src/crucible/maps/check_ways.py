"""The part of the check that walks: walls and gates, what can be reached, and how far the enemy is."""

import math
from collections.abc import Iterator
from itertools import pairwise

from crucible.field import GATES, WALLS, Field, Kind, Thing
from crucible.maps.shapes import Tile
from crucible.maps.walk import beside, reachable, way_to

RING_WITHIN = 30  # tiles from a Town Center beyond which nobody gets who is shut in by a wall
CHOKED_WITHIN = 42  # and the same where the walls stand across the ways of a closed map
FRONT = 1.1  # a player whose enemy is at most this much further than anybody's has an enemy next door
TWO_SIDES = 2
UNFAIR_ENEMY = 1.25  # times as long a way to the nearest enemy as another such player
GATHERED = (Kind.GOLD, Kind.STONE, Kind.BERRIES, Kind.SHEEP, Kind.DEER, Kind.BOAR, Kind.RELIC)
MINED = (Kind.GOLD, Kind.STONE, Kind.BERRIES)  # gone once they are gathered, so a way leads through them


def around(start: Thing) -> list[Tile]:
    """Return the tiles beside a Town Center."""
    return [beyond for tile in start.tiles() for beyond in beside(tile)]


def _tiles(field: Field, kinds: tuple[Kind, ...] | frozenset[Kind], player: int | None = None) -> set[Tile]:
    return {
        tile
        for thing in field.things
        if thing.kind in kinds and player in (None, thing.player)
        for tile in thing.tiles()
    }


def _side(field: Field, player: int) -> list[int]:
    """Return the players of one side, who start beside each other in the order of their numbers."""
    team = dict(zip(field.players(), field.teams or field.players(), strict=True))
    return [each for each in field.players() if team[each] == team[player]]


def _along(field: Field, side: list[int]) -> list[tuple[float, float]]:
    """Return points along the opening of a side, from the first start to the last."""
    starts = [(field.start(each).x, field.start(each).y) for each in side]
    parts = [n / 10 for n in range(1, 10)]
    return [*starts, *((a + (c - a) * n, b + (d - b) * n) for (a, b), (c, d) in pairwise(starts) for n in parts)]


def _holes(field: Field, *, closed: bool) -> Iterator[str]:
    """Where one player is walled, all are, and no ring relies on forest or anything else to be shut.

    On a `closed` map the walls stand only across the ways of each side, and the forest shuts the rest.
    """
    ring = _tiles(field, WALLS)
    if not ring:
        return
    within = CHOKED_WITHIN if closed else RING_WITHIN
    ring |= _tiles(field, (Kind.TREE,)) | field.water() if closed else set()
    for player in field.players():
        start = field.start(player)
        side = _side(field, player) if closed else [player]
        if not any(_tiles(field, WALLS, each) for each in side):
            yield f"Player {player} has no wall, and others have one."
            continue
        places = _along(field, side)
        inside = reachable(field.size, ring | set(start.tiles()), around(start))
        if any(min(math.dist(tile, place) for place in places) > within for tile in inside):
            yield f"The wall of player {player} has a hole."


def _behind(gate: Thing, start: Thing) -> list[Tile]:
    """Return the tiles on the far side of a gate."""
    if len({x for x, _ in gate.tiles()}) == 1:
        return [(x + (1 if gate.x > start.x else -1), y) for x, y in gate.tiles()]
    return [(x, y + (1 if gate.y > start.y else -1)) for x, y in gate.tiles()]


def _shut_gates(field: Field, blocked: set[Tile], *, closed: bool) -> Iterator[str]:
    """Every gate must lead to the open land, which is the largest piece of land behind any gate.

    On a `closed` map the gates shut each way off at both ends, so each must lead to the gate of another side.
    """
    gates = [(t, _behind(t, field.start(t.player))) for t in field.things if t.kind in GATES]
    pieces: list[set[Tile]] = []
    for _, behind in gates:
        if not any(set(behind) & piece for piece in pieces):
            pieces.append(reachable(field.size, blocked, behind))
    if not pieces:
        return
    if closed:
        for gate, behind in gates:
            piece = next((each for each in pieces if set(behind) & each), set[Tile]())
            side = _side(field, gate.player)
            if all(other.player in side or piece.isdisjoint(there) for other, there in gates):
                yield f"A gate of player {gate.player} leads nowhere."
        return
    land = max(pieces, key=len)
    for gate, behind in gates:
        if land.isdisjoint(behind):
            yield f"A gate of player {gate.player} leads nowhere."


def _lost(field: Field, blocked: set[Tile]) -> Iterator[str]:
    """With the gates open, one way on foot joins all players and everything that can be gathered but trees."""
    players = field.players()
    passable = _tiles(field, GATES) | _tiles(field, MINED)
    found = reachable(field.size, blocked - passable, around(field.start(players[0])))
    if any(found.isdisjoint(around(field.start(player))) for player in players[1:]):
        yield "There is no way on foot between the players."
        return
    lost = sum(t.kind in GATHERED and (int(t.x), int(t.y)) not in found for t in field.things)
    if lost:
        yield f"{lost} resources cannot be reached."


def _far_enemies(field: Field, blocked: set[Tile], *, closed: bool) -> Iterator[str]:
    """Those who have an enemy next door must have about the same way to him.

    A player in the middle of a team is further from the enemy by the nature of teams, and is left out. On a
    `closed` map two sides meet in tunnels that are as long for one as for the other: there is nothing to ask.
    """
    players = field.players()
    team = dict(zip(players, field.teams or players, strict=True))
    if closed and len(set(team.values())) == TWO_SIDES < len(players):
        return
    enemies = {p: [field.start(q) for q in players if team[q] != team[p]] for p in players}
    straight = {
        p: min(math.dist((field.start(p).x, field.start(p).y), (e.x, e.y)) for e in found)
        for p, found in enemies.items()
        if found
    }
    if not straight:
        return
    walk = blocked - _tiles(field, GATES)
    ways = [
        way_to(field.size, walk, around(field.start(p)), {tile for e in enemies[p] for tile in around(e)})
        for p, away in straight.items()
        if away <= FRONT * min(straight.values())
    ]
    if min(ways) < math.inf and max(ways) > UNFAIR_ENEMY * min(ways):
        yield f"The nearest enemy is {min(ways):.0f} tiles on foot for one player and {max(ways):.0f} for another."


def walking_problems(field: Field, blocked: set[Tile], *, closed: bool = False) -> Iterator[str]:
    """Return what is wrong with the walls and the ways of a map."""
    yield from _holes(field, closed=closed)
    yield from _shut_gates(field, blocked, closed=closed)
    yield from _lost(field, blocked)
    yield from _far_enemies(field, blocked, closed=closed)
