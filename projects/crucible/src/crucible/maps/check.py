"""Checks a map before it is offered: room, resources, fairness, and nothing on top of something else.

It reads only the finished map, and takes nothing for granted about how the map was made.
"""

import math
from collections.abc import Iterator, Mapping

from crucible.field import BLOCKS, DECORATION, GATES, WALLS, Field, Kind
from crucible.maps.check_ways import around, walking_problems
from crucible.maps.measure import Found, near
from crucible.maps.shapes import Tile
from crucible.maps.start import FOOD_OF
from crucible.maps.walk import reachable

FEWEST_PLAYERS = 2
FAR_APART = 55  # tiles between any two Town Centers
ROOM_WITHIN, ROOM = 12, 300  # free tiles that a player needs around the start
TREES, GOLD, STONE, FOOD = 80, 8, 5, 1800  # what each player needs near the start
SHEEP, VILLAGERS = 6, 3
INSIDE_WALLS = 40  # trees that a walled player has without opening a gate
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
    moving = [t for t in field.things if t.kind not in BLOCKS and t.kind not in DECORATION]
    if any(set(t.tiles()) & taken for t in moving):
        yield "An animal or unit stands inside an object."
    if len({tile for t in moving for tile in t.tiles()}) < len(moving):
        yield "Two animals or units stand on the same tile."
    if field.heights and _steep(field):
        yield "The ground rises by more than one step between two tiles."


def _steep(field: Field) -> bool:
    size, high = field.size, field.heights
    return any(
        abs(high[y * size + x] - high[b * size + a]) > 1
        for y in range(size)
        for x in range(size)
        for a, b in ((x + 1, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1))
        if 0 <= a < size and b < size
    )


def _needs(player: int, found: Mapping[Kind, Found], room: int, *, woods: bool) -> Iterator[str]:
    if room < ROOM:
        yield f"Player {player} has {room} free tiles around the start, and needs {ROOM}."
    for name, kind, least in (
        ("trees", Kind.TREE, TREES if woods else 0),
        ("gold mines", Kind.GOLD, GOLD),
        ("stone mines", Kind.STONE, STONE),
    ):
        if found[kind].count < least:
            yield f"Player {player} can reach {found[kind].count} {name} near the start, and needs {least}."
    if found[Kind.SHEEP].count < SHEEP:
        yield f"Player {player} can reach {found[Kind.SHEEP].count} sheep near the start, and needs {SHEEP}."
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


def _units(field: Field, player: int, *, woods: bool) -> Iterator[str]:
    """A player starts with Villagers and a Scout, and needs wood inside a wall."""
    own = [t for t in field.things if t.player == player]
    for kind, name, least in ((Kind.VILLAGER, "Villagers", VILLAGERS), (Kind.SCOUT, "Scout", 1)):
        if sum(t.kind is kind for t in own) < least:
            yield f"Player {player} has too few {name}."
    if not woods or not any(t.kind in WALLS for t in own):
        return
    start = field.start(player)
    stands = sum(
        t.kind is Kind.TREE and math.dist((t.x, t.y), (start.x, start.y)) < ROOM_WITHIN * 1.6 for t in field.things
    )
    if stands < INSIDE_WALLS:
        yield f"Player {player} has {stands} trees inside the walls, and needs {INSIDE_WALLS}."


def problems(field: Field, *, woods: bool = True) -> list[str]:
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
    found.extend(walking_problems(field, blocked))
    gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
    all_found: dict[int, dict[Kind, Found]] = {}
    for player, start in zip(players, starts, strict=True):
        found.extend(_units(field, player, woods=woods))
        all_found[player] = near(field, start, blocked - gates)
        here = reachable(field.size, blocked, around(start))
        room = sum(math.dist((x + 0.5, y + 0.5), (start.x, start.y)) <= ROOM_WITHIN for x, y in here)
        found.extend(_needs(player, all_found[player], room, woods=woods))
    found.extend(_unfair(all_found))
    return found
