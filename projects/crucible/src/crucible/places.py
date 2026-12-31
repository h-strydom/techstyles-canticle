"""Finds free tiles near a start, for what is added to a finished map."""

import math

from crucible.field import BLOCKS, Field, Kind, Thing
from crucible.maps.check_ways import around
from crucible.maps.walk import reachable

_HALF_TILE = 0.5
_ROOMY = 10.0  # tiles from the start within which what is given keeps a tile between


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


def gift_spots(used: set[tuple[int, int]], size: int, start: Thing, count: int) -> list[tuple[int, int]]:
    """Return a tile for each of `count` units, the closest free ones to the start, with room between them.

    Where there is not so much room, they stand closer, and at last on one another: a battle never fails for it.
    """
    near = sorted(
        ((x, y) for x in range(size) for y in range(size) if (x, y) not in used),
        key=lambda at: (math.dist((at[0] + _HALF_TILE, at[1] + _HALF_TILE), (start.x, start.y)), at),
    ) or [(int(start.x), int(start.y))]
    apart: list[tuple[int, int]] = []
    taken_up: set[tuple[int, int]] = set()
    for x, y in near:
        if len(apart) == count or math.dist((x + _HALF_TILE, y + _HALF_TILE), (start.x, start.y)) > _ROOMY:
            break
        if (x, y) not in taken_up:
            apart.append((x, y))
            taken_up |= {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    chosen = set(apart)
    found = [*apart, *(each for each in near if each not in chosen)][:count]
    return [found[at % len(found)] for at in range(count)]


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
