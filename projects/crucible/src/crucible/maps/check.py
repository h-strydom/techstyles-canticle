"""Checks a map before it is offered: room, resources, fairness, and nothing on top of something else.

It reads only the finished map, and takes nothing for granted about how the map was made.
"""

import math
from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import replace

from crucible.field import BLOCKS, DECORATION, FISH, GATES, WALLS, Field, Kind, Thing
from crucible.maps.check_ways import around, walking_problems
from crucible.maps.measure import NEAR, Found, near
from crucible.maps.shapes import Tile
from crucible.maps.start import FOOD_OF, Needs
from crucible.maps.walk import reachable

FEWEST_PLAYERS = 2
FAR_APART = 55  # tiles between any two Town Centers
ROOM_WITHIN, ROOM = 12, 300  # free tiles that a player needs around the start
TREES = 80  # what each player needs near the start, beside `Needs`
SHEEP, VILLAGERS = 6, 3
INSIDE_WALLS = 40  # trees that a walled player has without opening a gate
UNFAIR_WAY = 8.0  # tiles that the way to the nearest of a kind may differ between two players
UNFAIR_WOOD = 1.6  # times as many trees as another player
PLENTY_OF_WOOD = 150  # trees near the start
UNFAIR_PILES = 6  # gold, stone or bushes more than another player


def _stacked(field: Field) -> Iterator[str]:
    """Find objects on each other, on water, outside the map, and ground that rises too steeply."""
    outside = sum(not (0 <= x < field.size and 0 <= y < field.size) for t in field.things for x, y in t.tiles())
    if outside:
        yield f"{outside} tiles of objects lie outside the map."
    taken: set[Tile] = set()
    cliffs: set[Tile] = set()
    water = field.water()
    for thing in field.things:
        if thing.kind in DECORATION:
            continue
        tiles = set(thing.tiles())
        if bool(tiles & water) is not (thing.kind in FISH):
            yield f"A {thing.kind.value} stands {'on land' if thing.kind in FISH else 'in water'}."
        if thing.kind in BLOCKS:
            # The pieces of a cliff are one rock, and reach into each other at its corners.
            if tiles & (taken - cliffs if thing.kind is Kind.CLIFF else taken):
                yield f"A {thing.kind.value} stands on another object."
            taken |= tiles
            cliffs |= tiles if thing.kind is Kind.CLIFF else set()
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


def _needs(player: int, found: Mapping[Kind, Found], room: int, *, woods: bool, needs: Needs) -> Iterator[str]:
    if room < ROOM:
        yield f"Player {player} has {room} free tiles around the start, and needs {ROOM}."
    for name, kind, least in (
        ("trees", Kind.TREE, TREES if woods else 0),
        ("gold mines", Kind.GOLD, needs.gold),
        ("stone mines", Kind.STONE, needs.stone),
    ):
        if found[kind].count < least:
            yield f"Player {player} can reach {found[kind].count} {name} near the start, and needs {least}."
    if found[Kind.SHEEP].count < SHEEP:
        yield f"Player {player} can reach {found[Kind.SHEEP].count} sheep near the start, and needs {SHEEP}."
    food = sum(found[kind].count * each for kind, each in FOOD_OF.items())
    if food < needs.food:
        yield f"Player {player} can reach {food} food near the start, and needs {needs.food}."


def _unfair(all_found: Mapping[int, Mapping[Kind, Found]], beside: Mapping[int, int], *, closed: bool) -> Iterator[str]:
    """`beside` are the trees of a feature near each start: they may make up for wood, but make nobody rich.

    On a `closed` map allies have fewer trees beside their opening, and nobody runs out of them.
    """
    for kind in next(iter(all_found.values())):
        ways = [found[kind].nearest for found in all_found.values()]
        if min(ways) < math.inf and max(ways) - min(ways) > UNFAIR_WAY:
            yield f"The nearest {kind.value} is {min(ways):.0f} tiles away for one and {max(ways):.0f} for another."
    most = max(found[Kind.TREE].count for found in all_found.values())
    least = min(found[Kind.TREE].count + beside.get(player, 0) for player, found in all_found.items())
    if most > UNFAIR_WOOD * least and not (closed and least >= PLENTY_OF_WOOD):
        yield f"One player has {most} trees near the start and another {least}."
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


def _close_to(start: Thing) -> Iterator[Tile]:
    """Give the tiles whose middle lies within `ROOM_WITHIN` of a start."""
    reach = range(-ROOM_WITHIN - 2, ROOM_WITHIN + 3)
    for x, y in ((int(start.x) + dx, int(start.y) + dy) for dx in reach for dy in reach):
        if math.dist((x + 0.5, y + 0.5), (start.x, start.y)) <= ROOM_WITHIN:
            yield x, y


def problems(
    field: Field,
    *,
    woods: bool = True,
    needs: Needs | None = None,
    apart: frozenset[Tile] | None = None,
    closed: bool = False,
) -> list[str]:
    """Return what is wrong with a map. An empty list means that it can be offered.

    `closed` is a map of forest, where allies share an opening and walls stand only across the ways.
    """
    players = field.players()
    centres = Counter(t.player for t in field.things if t.kind is Kind.TOWN_CENTER)
    if len(players) < FEWEST_PLAYERS or len(set(centres.values())) > 1 or players != tuple(range(1, len(players) + 1)):
        return ["Each player needs as many Town Centers as the others, and there are at least two players."]
    found = list(_stacked(field))
    if found:
        return found
    starts = [field.start(player) for player in players]
    if any(math.dist((a.x, a.y), (b.x, b.y)) < FAR_APART for n, a in enumerate(starts) for b in starts[n + 1 :]):
        found.append(f"Two players are less than {FAR_APART} tiles apart.")
    blocked = field.blocked()
    found.extend(walking_problems(field, blocked, closed=closed))
    gates = {tile for t in field.things if t.kind in GATES for tile in t.tiles()}
    all_found: dict[int, dict[Kind, Found]] = {}
    # What a feature holds lies where the feature is, not at anybody's start.
    held = apart or frozenset[Tile]()
    own = replace(field, things=tuple(t for t in field.things if (int(t.x), int(t.y)) not in held))
    wood = [(t.x, t.y) for t in field.things if t.kind is Kind.TREE and (int(t.x), int(t.y)) in held]
    beside = {p: sum(math.dist(at, (s.x, s.y)) <= NEAR for at in wood) for p, s in zip(players, starts, strict=True)}
    here: set[Tile] = set()
    for player, start in zip(players, starts, strict=True):
        found.extend(_units(field, player, woods=woods and not closed))
        all_found[player] = near(own, start, blocked - gates)
        door = around(start)
        if here.isdisjoint(door):  # most starts share their land, which need not be walked once for each
            here = reachable(field.size, blocked, door)
        room = sum(tile in here for tile in _close_to(start))
        found.extend(_needs(player, all_found[player], room, woods=woods, needs=needs or Needs()))
    found.extend(_unfair(all_found, beside, closed=closed))
    return found
