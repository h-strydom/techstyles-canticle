"""Says which small plants and trees stand on a cliff as one sees it, and stay out (the owner, 2026-12-31).

A cliff's picture reaches over more tiles than those that block. cliffs.json holds for each of its 24 pictures the
tiles of which it covers a quarter or more, counted from the tile of the cliff, on ground of the same height.
"""

import json
import math
from collections.abc import Collection, Iterator, Mapping
from functools import cache
from importlib.resources import files
from typing import cast

from ror_missions.conversion import left_out, new_direction, new_object
from ror_missions.originals import Object, Original
from ror_missions.reach import CLOSED, SMALLEST, Ground, pieces

CLIFFS = frozenset(range(264, 273))

type _Tile = tuple[int, int]


@cache
def _footprints() -> Mapping[int, tuple[_Tile, ...]]:
    text = files("ror_missions").joinpath("cliffs.json").read_text(encoding="utf-8")
    found = cast("dict[str, list[list[int]]]", json.loads(text))
    return {int(frame): tuple((x, y) for x, y in tiles) for frame, tiles in found.items()}


def _height(original: Original, x: float, y: float) -> int:
    return original.heights[math.floor(y) * original.width + math.floor(x)]


def _cliffs(original: Original) -> list[Object]:
    return [each for each in original.neutral if not left_out(each.kind) and new_object(each.kind) in CLIFFS]


def _covered(original: Original) -> dict[int, set[_Tile]]:
    """Give by height of the cliff the tiles that its pictures cover."""
    found: dict[int, set[_Tile]] = {}
    for cliff in _cliffs(original):
        tiles = found.setdefault(_height(original, cliff.x, cliff.y), set())
        frame = int(new_direction(cliff.kind, cliff.rotation))
        for x, y in _footprints()[frame]:
            tiles.add((math.floor(cliff.x) + x, math.floor(cliff.y) + y))
    return found


def _is_covered(thing: Object, original: Original, covered: dict[int, set[_Tile]]) -> bool:
    height = _height(original, thing.x, thing.y)
    # One level up is drawn half a tile further back, towards larger x and smaller y.
    return any(
        (math.floor(thing.x + (height - level) / 2), math.floor(thing.y - (height - level) / 2)) in tiles
        for level, tiles in covered.items()
    )


def _lands(original: Original) -> set[int]:
    """Give the tiles from which a villager can walk about: only water and cliffs are in the way for good."""
    cliffs = [(each.kind, each.x, each.y) for each in _cliffs(original)]
    numbers = pieces(Ground("original", original.width, original.terrain, cliffs), "foot")
    sizes: dict[int, int] = {}
    for number in numbers:
        sizes[number] = sizes.get(number, 0) + 1
    return {tile for tile, number in enumerate(numbers) if number != CLOSED and sizes[number] >= SMALLEST}


def _beside(thing: Object, width: int) -> Iterator[int]:
    """Give the tile of a thing and those around it."""
    for y in range(math.floor(thing.y) - 1, math.floor(thing.y) + 2):
        for x in range(math.floor(thing.x) - 1, math.floor(thing.x) + 2):
            if 0 <= x < width and 0 <= y < width:
                yield y * width + x


def on_cliffs(original: Original, plants: Collection[int], trees: Collection[int]) -> frozenset[int]:
    """Give the places in `original.neutral` of the covered plants, and of the covered trees that nobody can fell."""
    covered = _covered(original)
    if not covered:
        return frozenset()
    lands = _lands(original)
    out: set[int] = set()
    for place, thing in enumerate(original.neutral):
        if left_out(thing.kind):
            continue
        kind = new_object(thing.kind)
        if kind not in plants and kind not in trees:
            continue
        if not _is_covered(thing, original, covered):
            continue
        if kind in plants or lands.isdisjoint(_beside(thing, original.width)):
            out.add(place)
    return frozenset(out)
