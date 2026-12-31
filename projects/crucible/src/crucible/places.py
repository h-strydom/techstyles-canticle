"""Finds free tiles near a start, for what is added to a finished map."""

import math

from crucible.field import BLOCKS, Field, Kind, Thing
from crucible.maps.check_ways import around
from crucible.maps.walk import reachable

_HALF_TILE = 0.5
GIFT_STEP = 2  # as `give.script` lays out the units that it creates


class NoRoomError(ValueError):
    """The map has no room for what a battle adds to it."""

    def __init__(self) -> None:
        super().__init__("The map has no room for what comes with this battle, so roll another one.")


def taken(field: Field) -> set[tuple[int, int]]:
    """Return the tiles that have something on them, or water."""
    return field.blocked() | {tile for thing in field.things for tile in thing.tiles()}


def closed_to(field: Field, start: Thing) -> set[tuple[int, int]]:
    """Return the tiles that are taken, and those that nobody can walk to from this start."""
    walkable = reachable(field.size, field.blocked(), around(start))
    return taken(field) | {(x, y) for x in range(field.size) for y in range(field.size) if (x, y) not in walkable}


def closest_free(used: set[tuple[int, int]], size: int, start: Thing, kind: Kind, away: float) -> Thing:
    """Return a new object on free tiles, as close to the start as it goes, and at least `away` from it."""
    wide = BLOCKS.get(kind, (_HALF_TILE, _HALF_TILE))[0]
    middle = 0.0 if wide.is_integer() else _HALF_TILE  # of an even number of tiles it is on a corner of them
    places = (Thing(kind, x + middle, y + middle) for x in range(1, size - 1) for y in range(1, size - 1))
    free = (
        thing
        for thing in places
        if not used & set(thing.tiles()) and math.dist((thing.x, thing.y), (start.x, start.y)) >= away
    )
    found = min(
        free, key=lambda thing: (math.dist((thing.x, thing.y), (start.x, start.y)), thing.x, thing.y), default=None
    )
    if found is None:
        raise NoRoomError
    return found


def gift_start(used: set[tuple[int, int]], size: int, start: Thing, count: int, in_a_row: int) -> tuple[int, int]:
    """Return the tile closest to the start from which `count` units all get a free tile.

    Raises:
        NoRoomError: the map has no such place.
    """
    spots = [(GIFT_STEP * (n % in_a_row), GIFT_STEP * (n // in_a_row)) for n in range(count)]
    width = 1 + max((x for x, _ in spots), default=0)
    height = 1 + max((y for _, y in spots), default=0)
    near = sorted(
        ((x, y) for x in range(1, size - width) for y in range(1, size - height)),
        key=lambda at: (math.dist((at[0] + _HALF_TILE, at[1] + _HALF_TILE), (start.x, start.y)), at),
    )
    for x, y in near:
        if not used & {(x + dx, y + dy) for dx, dy in spots}:
            return x, y
    raise NoRoomError


def free_square(used: set[tuple[int, int]], size: int, start: Thing, side: int) -> tuple[int, int]:
    """Return the first tile of the square of free tiles, `side` each way, that is closest to the start.

    Raises:
        NoRoomError: the map has no such place.
    """
    middle = side / 2
    near = sorted(
        ((x, y) for x in range(1, size - side) for y in range(1, size - side)),
        key=lambda at: (math.dist((at[0] + middle, at[1] + middle), (start.x, start.y)), at),
    )
    for x, y in near:
        if not used & {(x + dx, y + dy) for dx in range(side) for dy in range(side)}:
            return x, y
    raise NoRoomError
