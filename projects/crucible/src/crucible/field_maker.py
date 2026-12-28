"""Makes a small land map from a seed: flat, with forests, gold, stone, hunt and berries.

One half is made, and the other is the same turned by half a circle. So both players get the same.
"""

import math
import random
from typing import final

from crucible.field import ENEMY, YOU, Field, Kind, Thing
from crucible.field_check import problems

SIZE = 120  # tiles, the game's smallest size
FROM_MIDDLE = 40  # tiles from the middle of the map to each start
CLEAR = 8  # tiles around a start where only what is placed on purpose stands
TRIES = 20

Tile = tuple[int, int]


class NoMapError(Exception):
    """No map passed the checks."""


class _NoPlaceError(Exception):
    pass


@final
class _Half:
    """What is made for one half. `taken` holds the tiles of both halves, so that they never overlap."""

    def __init__(self, randomness: random.Random, start: Tile) -> None:
        self.random = randomness
        self.start = start
        self.clear = (start, (SIZE - start[0], SIZE - start[1]))
        self.things: list[Thing] = []
        self.taken: set[Tile] = set()

    def add(self, kind: Kind, x: float, y: float, player: int = 0) -> None:
        thing = Thing(kind, x, y, player)
        self.things.append(thing)
        for tx, ty in thing.tiles():
            self.taken |= {(tx, ty), (SIZE - 1 - tx, SIZE - 1 - ty)}

    def free(self, tile: Tile, *, outside_the_town: bool) -> bool:
        x, y = tile
        if not (1 <= x < SIZE - 1 and 1 <= y < SIZE - 1) or tile in self.taken:
            return False
        if not outside_the_town:
            return True
        return all(math.dist((x + 0.5, y + 0.5), start) > CLEAR for start in self.clear)

    def spot(self, around: Tile, near: float, far: float, *, outside_the_town: bool) -> Tile:
        for _ in range(200):
            angle, distance = self.random.uniform(0, math.tau), self.random.uniform(near, far)
            tile = (int(around[0] + distance * math.cos(angle)), int(around[1] + distance * math.sin(angle)))
            if self.free(tile, outside_the_town=outside_the_town):
                return tile
        raise _NoPlaceError

    def group(self, kind: Kind, count: int, distance: tuple[float, float], *, around: Tile | None = None) -> None:
        """Put objects of one kind on tiles that touch, somewhere at this distance from the start."""
        near, far = distance
        outside = far > CLEAR
        group = [self.spot(around or self.start, near, far, outside_the_town=outside)]
        self.add(kind, group[0][0] + 0.5, group[0][1] + 0.5)
        for _ in range(count * 40):
            if len(group) == count:
                return
            x, y = self.random.choice(group)
            dx, dy = self.random.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            tile = (x + dx, y + dy)
            if self.free(tile, outside_the_town=outside):
                group.append(tile)
                self.add(kind, tile[0] + 0.5, tile[1] + 0.5)
        raise _NoPlaceError


def _town(half: _Half) -> None:
    x, y = half.start
    half.add(Kind.TOWN_CENTER, x, y, YOU)
    for dx in (-1.5, -0.5, 0.5):
        half.add(Kind.VILLAGER, x + dx, y + 2.5, YOU)
    half.add(Kind.SCOUT, x + 3.5, y + 0.5, YOU)


def _resources(half: _Half) -> None:
    half.group(Kind.SHEEP, 4, (5, 7))
    half.group(Kind.BERRIES, 6, (10, 13))
    half.group(Kind.GOLD, 7, (11, 15))
    half.group(Kind.STONE, 5, (13, 18))
    half.group(Kind.BOAR, 1, (16, 19))
    half.group(Kind.BOAR, 1, (16, 19))
    half.group(Kind.DEER, 4, (17, 22))
    half.group(Kind.GOLD, 4, (21, 26))
    half.group(Kind.STONE, 4, (21, 26))
    for _ in range(2):
        half.group(Kind.SHEEP, 2, (16, 22))
    for _ in range(4):
        half.group(Kind.TREE, half.random.randint(40, 60), (13, 22))
    for _ in range(12):
        half.group(Kind.TREE, half.random.randint(15, 50), (0, 45), around=(SIZE // 2, SIZE // 2))


def _turned(thing: Thing) -> Thing:
    return Thing(thing.kind, SIZE - thing.x, SIZE - thing.y, ENEMY if thing.player == YOU else thing.player)


def _attempt(randomness: random.Random) -> Field:
    angle = randomness.uniform(0, math.tau)
    middle = SIZE / 2
    start = (round(middle + FROM_MIDDLE * math.cos(angle)), round(middle + FROM_MIDDLE * math.sin(angle)))
    half = _Half(randomness, start)
    _town(half)
    _resources(half)
    return Field(SIZE, (*half.things, *map(_turned, half.things)))


def make(seed: int) -> Field:
    """Return the map of a seed, which passed every check. The same seed gives the same map.

    Raises:
        NoMapError: no try passed.
    """
    last = "there was no room for all objects"
    for number in range(TRIES):
        try:
            field = _attempt(random.Random(f"{seed}:{number}"))
        except _NoPlaceError:
            continue
        found = problems(field)
        if not found:
            return field
        last = found[0]
    raise NoMapError(f"Seed {seed} gave no good map in {TRIES} tries: {last}")
