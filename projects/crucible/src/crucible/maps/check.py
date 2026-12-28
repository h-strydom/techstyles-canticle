"""Checks a map before it is offered: room, resources, ways, fairness, and nothing on top of something else.

It reads only the finished map, and takes nothing for granted about how the map was made.
"""

import math
from collections.abc import Iterator, Mapping

from crucible.field import BLOCKS, DECORATION, GATES, WALLS, Field, Kind, Thing
from crucible.maps.measure import Found, near
from crucible.maps.shapes import Tile
from crucible.maps.start import FOOD_OF
from crucible.maps.walk import beside, reachable

FEWEST_PLAYERS = 2
FAR_APART = 55  # tiles between any two Town Centers
ROOM_WITHIN, ROOM = 12, 300  # free tiles that a player needs around the start
TREES, GOLD, STONE, FOOD = 80, 8, 5, 1800  # what each player needs near the start
INSIDE_WALLS = 40  # trees that a walled player reaches without opening a gate
UNFAIR_WAY = 8.0  # tiles that the way to the nearest of a kind may differ between two players
UNFAIR_WOOD = 1.6  # times as many trees as another player
UNFAIR_PILES = 6  # gold, stone or bushes more than another player


def _stacked(field: Field) -> Iterator[str]:
    """Find objects on each other, on water, outside the map, and ground that rises too steeply."""
    outside = sum(not (0 <= x < field.size and 0 <= y < field.size) for t in field.things for x, y in t.tiles())
    if outside:
        yield f"{outside} tiles of objects lie outside the map."
    taken: set[Tile] = set()
    water = field.water()
    for thing in field.things:
        if thing.kind in DECORATION:
            continue
        tiles = set(thing.tiles())
        if tiles & water:
            yield f"A {thing.kind.value} stands in water."
        if thing.kind in BLOCKS:
            if tiles & taken:
                yield f"A {thing.kind.value} stands on another object."
            taken |= tiles
    moving = (t for t in field.things if t.kind not in BLOCKS and t.kind not in DECORATION)
    if any(set(t.tiles()) & taken for t in moving):
        yield "An animal or unit stands inside an object."
    if field.heights and _steep(field):
        yield "The ground rises by more than one step between two tiles."


def _steep(field: Field) -> bool:
    size, high = field.size, field.heights
    return any(
        (x + 1 < size and abs(high[y * size + x] - high[y * size + x + 1]) > 1)
        or (y + 1 < size and abs(high[y * size + x] - high[(y + 1) * size + x]) > 1)
        for y in range(size)
        for x in range(size)
    )


def _around(start: Thing) -> list[Tile]:
    return [beyond for tile in start.tiles() for beyond in beside(tile)]


def _needs(player: int, found: Mapping[Kind, Found], room: int) -> Iterator[str]:
    if room < ROOM:
        yield f"Player {player} has {room} free tiles around the start, and needs {ROOM}."
    for name, kind, least in (
        ("trees", Kind.TREE, TREES),
        ("gold mines", Kind.GOLD, GOLD),
        ("stone mines", Kind.STONE, STONE),
    ):
        if found[kind].count < least:
            yield f"Player {player} can reach {found[kind].count} {name} near the start, and needs {least}."
    food = sum(found[kind].count * each for kind, each in FOOD_OF.items())
    if food < FOOD:
        yield f"Player {player} can reach {food} food near the start, and needs {FOOD}."


def _unfair(all_found: Mapping[int, Mapping[Kind, Found]]) -> Iterator[str]:
    for kind in next(iter(all_found.values())):
        ways = [found[kind].nearest for found in all_found.values()]
        if min(ways) < math.inf and max(ways) - min(ways) > UNFAIR_WAY:
            yield f"The nearest {kind.value} is {min(ways):.0f} tiles away for one and {max(ways):.0f} for another."
    trees = [found[Kind.TREE].count for found in all_found.values()]
    if max(trees) > UNFAIR_WOOD * min(trees):
        yield f"One player has {max(trees)} trees near the start and another {min(trees)}."
    for kind in (Kind.GOLD, Kind.STONE, Kind.BERRIES):
        counts = [found[kind].count for found in all_found.values()]
        if max(counts) - min(counts) > UNFAIR_PILES:
            yield f"One player has {max(counts)} {kind.value} near the start and another {min(counts)}."


def _walls(field: Field, player: int, blocked: set[Tile]) -> Iterator[str]:
    """A walled start must be shut while its gates are, and hold wood."""
    if not any(t.player == player and t.kind in WALLS for t in field.things):
        return
    start = field.start(player)
    inside = reachable(field.size, blocked, _around(start))
    if any(math.dist(tile, (start.x, start.y)) > ROOM_WITHIN * 2.5 for tile in inside):
        yield f"The wall of player {player} has a hole."
        return
    wood = sum(t.kind is Kind.TREE and any(b in inside for b in beside((int(t.x), int(t.y)))) for t in field.things)
    stands = sum(
        t.kind is Kind.TREE and math.dist((t.x, t.y), (start.x, start.y)) < ROOM_WITHIN * 1.6 for t in field.things
    )
    if stands < INSIDE_WALLS or not wood:
        yield f"Player {player} has {stands} trees inside the walls, and needs {INSIDE_WALLS}."


def _ways(field: Field, blocked: set[Tile]) -> Iterator[str]:
    """With the gates open, one way on foot joins all players and everything that can be gathered but trees."""
    gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
    players = field.players()
    found = reachable(field.size, blocked - gates, _around(field.start(players[0])))
    for player in players[1:]:
        if found.isdisjoint(_around(field.start(player))):
            yield "There is no way on foot between the players."
            return
    lost = 0
    for thing in field.things:
        if thing.kind in (Kind.GOLD, Kind.STONE, Kind.BERRIES, Kind.SHEEP, Kind.DEER, Kind.BOAR):
            tile = (int(thing.x), int(thing.y))
            # A mine in the middle of its pile is reached once the mines around it are gone.
            beyond = [t for step in beside(tile) for t in (step, *beside(step))]
            lost += tile not in found and found.isdisjoint(beyond)
    if lost:
        yield f"{lost} resources cannot be reached."


def problems(field: Field) -> list[str]:
    """Return what is wrong with a map. An empty list means that it can be offered."""
    players = field.players()
    centres = sum(t.kind is Kind.TOWN_CENTER for t in field.things)
    if len(players) < FEWEST_PLAYERS or centres != len(players) or players != tuple(range(1, len(players) + 1)):
        return ["Each player needs exactly one Town Center, and there are at least two players."]
    found = list(_stacked(field))
    if found:
        return found
    starts = [field.start(player) for player in players]
    if any(math.dist((a.x, a.y), (b.x, b.y)) < FAR_APART for n, a in enumerate(starts) for b in starts[n + 1 :]):
        found.append(f"Two players are less than {FAR_APART} tiles apart.")
    blocked = field.blocked()
    found.extend(_ways(field, blocked))
    gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
    all_found: dict[int, dict[Kind, Found]] = {}
    for player, start in zip(players, starts, strict=True):
        found.extend(_walls(field, player, blocked))
        all_found[player] = near(field, start, blocked - gates)
        here = reachable(field.size, blocked, _around(start))
        room = sum(math.dist((x + 0.5, y + 0.5), (start.x, start.y)) <= ROOM_WITHIN for x, y in here)
        found.extend(_needs(player, all_found[player], room))
    found.extend(_unfair(all_found))
    return found
