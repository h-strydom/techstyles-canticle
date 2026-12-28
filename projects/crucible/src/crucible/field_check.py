"""Checks a map before it is offered: room to build, resources, distance, and a way between the players.

It reads only the finished map, and takes nothing for granted about how the map was made.
"""

import math
from collections.abc import Iterator

from crucible.field import ENEMY, PLAYERS, YOU, Field, Kind, Thing

FAR_APART = 60  # tiles between the two Town Centers
ROOM_WITHIN, ROOM = 12, 300  # free tiles that a player needs around the start
NEAR = 30  # tiles within which the resources of a player count
# What each player needs, by the sorts that stand for one another.
NEEDS: tuple[tuple[str, tuple[Kind, ...], int], ...] = (
    ("trees", (Kind.TREE,), 80),
    ("gold mines", (Kind.GOLD,), 7),
    ("stone mines", (Kind.STONE,), 5),
    ("forage bushes", (Kind.BERRIES,), 6),
    ("animals to hunt or herd", (Kind.SHEEP, Kind.DEER, Kind.BOAR), 8),
)

Tile = tuple[int, int]


def _beside(tile: Tile) -> tuple[Tile, Tile, Tile, Tile]:
    x, y = tile
    return (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)


def _reachable(field: Field, blocked: set[Tile], start: Thing) -> set[Tile]:
    """Return the free tiles that a way leads to from the edge of a Town Center, without corners."""
    free = {(x, y) for x in range(field.size) for y in range(field.size)} - blocked
    found = {beside for tile in start.tiles() for beside in _beside(tile) if beside in free}
    todo = list(found)
    while todo:
        for tile in _beside(todo.pop()):
            if tile in free and tile not in found:
                found.add(tile)
                todo.append(tile)
    return found


def _can_be_reached(thing: Thing, reachable: set[Tile]) -> bool:
    """An animal is reached on its own tile. What blocks is reached from a tile beside it."""
    return any(tile in reachable or not reachable.isdisjoint(_beside(tile)) for tile in thing.tiles())


def _of_one_player(field: Field, player: int, reachable: set[Tile]) -> Iterator[str]:
    start = field.start(player)
    here = (start.x, start.y)
    room = sum(math.dist((x + 0.5, y + 0.5), here) <= ROOM_WITHIN for x, y in reachable)
    if room < ROOM:
        yield f"Player {player} has {room} free tiles around the start, and needs {ROOM}."
    near = [thing for thing in field.things if math.dist((thing.x, thing.y), here) <= NEAR]
    for name, kinds, least in NEEDS:
        count = sum(thing.kind in kinds and _can_be_reached(thing, reachable) for thing in near)
        if count < least:
            yield f"Player {player} can reach {count} {name} near the start, and needs {least}."


def problems(field: Field) -> list[str]:
    """Return what is wrong with a map for two players. An empty list means that it can be offered."""
    for player in PLAYERS:
        if sum(t.player == player and t.kind is Kind.TOWN_CENTER for t in field.things) != 1:
            return ["Each of the two players needs exactly one Town Center."]
    outside = sum(not (0 <= x < field.size and 0 <= y < field.size) for t in field.things for x, y in t.tiles())
    if outside:
        return [f"{outside} tiles of objects lie outside the map."]
    blocked = field.blocked()
    found: list[str] = []
    one, other = field.start(YOU), field.start(ENEMY)
    if math.dist((one.x, one.y), (other.x, other.y)) < FAR_APART:
        found.append(f"The players are less than {FAR_APART} tiles apart.")
    reachable = {player: _reachable(field, blocked, field.start(player)) for player in PLAYERS}
    if reachable[YOU].isdisjoint(reachable[ENEMY]):
        found.append("There is no way on foot between the players.")
    for player in PLAYERS:
        found.extend(_of_one_player(field, player, reachable[player]))
    return found
