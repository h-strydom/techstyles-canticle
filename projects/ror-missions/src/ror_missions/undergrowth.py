"""Says which small plants of a mission stay out, so that units, buildings and paths are easy to see.

The plants of Return of Rome are far larger than the shrubs of the original, and Yamato 1 had more than one for each
tile: "almost impossible to see" (the owner, 2026-12-30). A plant keeps a distance to the next one and to everything
that somebody wants to see. Every build leaves out the same ones.
"""

import math
from collections import defaultdict
from collections.abc import Iterator

from ror_missions.cliffs import on_cliffs
from ror_missions.conversion import left_out, new_object
from ror_missions.originals import Object, Original
from ror_missions.reach import footprint
from ror_missions.rocks import mixed

SPACING = 0.9  # Tiles between two shrubs in the open. The one number to change: more is barer, 0 keeps every plant.
UNDER_TREES = 0.6  # So much closer they stand on the tile of a tree, where nobody can walk.
CLEAR_OF_PLAYERS = 2.0  # Tiles around what a player owns, from the edge of a building.
CLEAR_OF_OTHERS = 1.0  # And around what of nobody is no scenery: animals, mines, bushes, ruins and paths.

# By the size of the picture: a jungle plant covers 2.5 times what a shrub does, a patch of grass 3 tiles across.
SHRUBS = {1351: 1.6, 1362: 1.0, 1359: 1.0}  # Jungle plant, green shrub and dry grass.
PATCHES = {301: 2.5, 1033: 2.5}  # Grass clump and desert patch. They lie flat, and keep apart among themselves.
FOLIAGE = frozenset({*SHRUBS, *PATCHES, 709, 1365})  # With cactus and dead plant: none of it stands on a cliff.
TREES = frozenset({349, 350, 351, 411, 1248, 1250, 1347, 1348, 1349, 2731})
# Cliffs, rocks, rubble, driftwood, cactus, skeleton, stump, waterfall, dead plant and hawk.
SCENERY = frozenset({*range(264, 273), 396, 863, 2740, 709, 710, 809, 2598, 1365, 96})

type _Tile = tuple[int, int]


def _tile(x: float, y: float) -> _Tile:
    return math.floor(x), math.floor(y)


def _around(tile: _Tile, far: int) -> Iterator[_Tile]:
    for x in range(tile[0] - far, tile[0] + far + 1):
        for y in range(tile[1] - far, tile[1] + far + 1):
            yield x, y


def _cleared(original: Original) -> dict[_Tile, list[tuple[float, float, float, float, float]]]:
    """Give by tile what must stay free near it: middle, half size and the distance."""
    found: defaultdict[_Tile, list[tuple[float, float, float, float, float]]] = defaultdict(list)
    nobody = [(thing, CLEAR_OF_OTHERS) for thing in original.neutral]
    owned = [(thing, CLEAR_OF_PLAYERS) for player in original.players for thing in player.objects]
    for thing, clear in nobody + owned:
        if left_out(thing.kind):
            continue
        kind = new_object(thing.kind)
        if kind in SHRUBS or kind in PATCHES or kind in TREES or kind in SCENERY:
            continue
        half_x, half_y = footprint(kind) or (0.0, 0.0)
        far = math.ceil(clear + max(half_x, half_y))
        for tile in _around(_tile(thing.x, thing.y), far):
            found[tile].append((thing.x, thing.y, half_x, half_y, clear))
    return found


def _is_clear(thing: Object, cleared: dict[_Tile, list[tuple[float, float, float, float, float]]]) -> bool:
    return all(
        math.hypot(max(0.0, abs(thing.x - x) - half_x), max(0.0, abs(thing.y - y) - half_y)) >= clear
        for x, y, half_x, half_y, clear in cleared.get(_tile(thing.x, thing.y), ())
    )


def _spread(plants: list[tuple[int, Object, float]], spacing: float) -> Iterator[int]:
    """Give the places of those that find no room, one after the other in a mixed order, so that no grid shows.

    Two keep `spacing` times the mean of their sizes between them.
    """
    if not plants:
        return
    far = math.ceil(spacing * max(size for _, _, size in plants))
    kept: defaultdict[_Tile, list[tuple[Object, float]]] = defaultdict(list)
    for place, thing, size in sorted(plants, key=lambda each: (mixed((each[1].x, each[1].y)), each[0])):
        tile = _tile(thing.x, thing.y)
        near = (other for each in _around(tile, far) for other in kept.get(each, ()))
        if any(math.dist((thing.x, thing.y), (o.x, o.y)) < spacing * (size + other) / 2 for o, other in near):
            yield place
        else:
            kept[tile].append((thing, size))


def left_bare(original: Original, spacing: float | None = None) -> frozenset[int]:
    """Give the places in `original.neutral` of what stays out: for the view of units, and on cliffs."""
    spacing = SPACING if spacing is None else spacing
    on_a_cliff = on_cliffs(original, FOLIAGE, TREES)
    if not spacing:
        return on_a_cliff
    cleared = _cleared(original)
    wooded = {
        _tile(thing.x, thing.y)
        for thing in original.neutral
        if not left_out(thing.kind) and new_object(thing.kind) in TREES
    }
    out: set[int] = set(on_a_cliff)
    groups: tuple[list[tuple[int, Object, float]], ...] = ([], [])
    for place, thing in enumerate(original.neutral):
        if place in on_a_cliff or left_out(thing.kind):
            continue
        kind = new_object(thing.kind)
        for group, sizes in zip(groups, (SHRUBS, PATCHES), strict=True):
            if kind not in sizes:
                continue
            if _is_clear(thing, cleared):
                shade = UNDER_TREES if _tile(thing.x, thing.y) in wooded else 1.0
                group.append((place, thing, sizes[kind] * shade))
            else:
                out.add(place)
    for group in groups:
        out.update(_spread(group, spacing))
    return frozenset(out)
