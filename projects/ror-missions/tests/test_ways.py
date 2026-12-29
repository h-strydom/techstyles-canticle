"""What we add to a map shuts no way (#4287): a Farm lay in the only gate of a town, a pit in the way out of one.

For all that changes.json places: a unit that is two tiles wide, and one that is one wide, reaches all that it reached
in the original from the town and from the person's side, but for the ground that the buildings themselves take.
"""

import math
from collections.abc import Iterator
from functools import cache

import pytest

from ror_missions.comfort import switched_on
from ror_missions.conversion import new_object
from ror_missions.grid import on_grid
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.reach import footprint

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
PLACED = [
    *("glory-of-greece-5", "voices-of-babylon-8", "ascent-of-egypt-6", "ascent-of-egypt-7", "ascent-of-egypt-8"),
    *("glory-of-greece-8", "voices-of-babylon-1", "voices-of-babylon-7", "reign-of-the-hittites-1"),
    *("reign-of-the-hittites-2", "yamato-4", "yamato-6"),
]
WATER = {1, 22}
OPEN_LAND = 100  # Places. A piece of land with fewer is a pocket, in which a villager is shut.
FROM_A_WALL = 3  # Tiles. Nothing of ours stands nearer to one, so no opening in it gets narrower.
RESOURCES = {"Berry Bush", "Gold Mine", "Stone Mine", "Farm", "Gazelle", "Shore Fish"}

type Tile = tuple[int, int]


def _tiles(thing: Object) -> set[Tile]:
    """Give the tiles that a building, a tree or a mine takes, and nothing for what walks."""
    try:
        kind = new_object(thing.kind)
    except KeyError:
        return set()
    size = footprint(kind)
    if size is None:
        return set()
    x, y = on_grid(kind, thing.x, thing.y)
    return {
        (i, j)
        for i in range(math.floor(x - size[0]), math.ceil(x + size[0]))
        for j in range(math.floor(y - size[1]), math.ceil(y + size[1]))
    }


def _things(original: Original) -> Iterator[Object]:
    yield from original.neutral
    for player in original.players:
        yield from player.objects


@cache
def _maps(mission: str) -> tuple[Original, Original, list[tuple[int, Object]]]:
    original = load(MISSIONS[mission])
    built = wanted(original, mission, switched_on())
    before = {thing.id for thing in _things(original)}
    added = [(player.number, t) for player in built.players for t in player.objects if t.id not in before]
    return original, built, added


def _open(built: Original, closed: set[Tile], wide: int) -> set[Tile]:
    """Give the places where a unit of this width can stand, each by its lowest tile."""
    free = {
        (x, y)
        for x in range(built.width)
        for y in range(built.height)
        if built.terrain[y * built.width + x] not in WATER and (x, y) not in closed
    }
    return {(x, y) for x, y in free if all((x + i, y + j) in free for i in range(wide) for j in range(wide))}


def _pieces(places: set[Tile]) -> dict[Tile, int]:
    found: dict[Tile, int] = {}
    for number, start in enumerate(places):
        queue = [] if start in found else [start]
        _ = found.setdefault(start, number)
        while queue:
            x, y = queue.pop()
            for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if step in places and step not in found:
                    found[step] = number
                    queue.append(step)
    return found


def _beside(tiles: set[Tile], far: int) -> set[Tile]:
    reach = range(-far, far + 1)
    return {(x + i, y + j) for x, y in tiles for i in reach for j in reach}


@pytest.mark.parametrize("wide", [1, 2])
@pytest.mark.parametrize("mission", PLACED)
def test_the_town_and_your_side_reach_what_they_reached(mission: str, wide: int) -> None:
    _, built, added = _maps(mission)
    new = {thing.id for _, thing in added}
    before = {tile for thing in _things(built) if thing.id not in new for tile in _tiles(thing)}
    after = before | {tile for _, thing in added for tile in _tiles(thing)}
    old, now = _pieces(_open(built, before, wide)), _pieces(_open(built, after, wide))
    owners = {1} | {number for number, _ in added}
    mine = {tile for player in built.players if player.number in owners for t in player.objects for tile in _tiles(t)}
    mine |= {(int(t.x), int(t.y)) for t in built.players[0].objects}
    theirs = {old[tile] for tile in _beside(mine, wide) if tile in old}
    for piece in theirs:
        left = [now[tile] for tile, number in old.items() if number == piece and tile in now]
        assert len(set(left)) <= 1, f"cut in {len(set(left))}: {sorted(left.count(each) for each in set(left))}"


@pytest.mark.parametrize("mission", PLACED)
def test_nothing_of_ours_stands_at_a_wall(mission: str) -> None:
    _, built, added = _maps(mission)
    walls = {tile for t in _things(built) if (object_name(t.kind) or "").endswith("Wall") for tile in _tiles(t)}
    near = _beside(walls, FROM_A_WALL - 1)
    for _, thing in added:
        tiles = _tiles(thing) or {(int(thing.x), int(thing.y))}
        assert not tiles & near, (object_name(thing.kind), thing.x, thing.y)


@pytest.mark.parametrize("mission", PLACED)
def test_every_added_villager_reaches_his_town_center_and_something_to_gather(mission: str) -> None:
    _, built, added = _maps(mission)
    closed = {tile for thing in _things(built) for tile in _tiles(thing) if object_name(thing.kind) != "Farm"}
    ways = _pieces(_open(built, closed, 1))
    trees = {tile for t in built.neutral if _is_tree(t) for tile in _tiles(t)}
    for number, villager in ((n, t) for n, t in added if object_name(t.kind) == "Villager"):
        piece = ways[int(villager.x), int(villager.y)]
        places = {tile for tile, each in ways.items() if each == piece}
        assert len(places) >= OPEN_LAND, (villager.x, villager.y)
        centres = [t for t in built.players[number - 1].objects if object_name(t.kind) == "Town Center"]
        assert any(_beside(_tiles(t), 1) & places for t in centres), (villager.x, villager.y)
        wanted_here = [t for t in _things(built) if object_name(t.kind) in RESOURCES]
        food = {tile for t in wanted_here for tile in (_tiles(t) or {(int(t.x), int(t.y))})}
        assert _beside(food | trees, 1) & places, (villager.x, villager.y)


def _is_tree(thing: Object) -> bool:
    try:
        return footprint(new_object(thing.kind)) is not None and object_name(thing.kind).startswith("object")
    except KeyError:
        return False
