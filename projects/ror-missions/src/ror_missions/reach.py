"""Compares where one can go in the original and in a scenario of Return of Rome, on foot and by ship.

A tile is closed when its ground carries nobody, or when something that fills it stands there. Two tiles belong
together when a way of open tiles leads from one to the other, without corners. footprints.json holds the facts of both
games. What walks or flies is not in the way, and a gate is a wall.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Collection, Iterable, Iterator
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

SMALLEST = 30  # Tiles. A smaller piece of land or water is a pocket: too small for a camp.
CLOSED = -1
Thing = tuple[int, float, float]  # What it is, and the middle of its place.


class _Game(TypedDict):
    foot: list[int]
    ship: list[int]
    blocks: dict[str, list[float]]


@dataclass(frozen=True)
class Ground:
    """The map of one game: its ground, row by row, and what stands on it."""

    game: str  # "original" or "rome".
    width: int
    terrain: bytes
    things: Iterable[Thing]


@cache
def _game(name: str) -> _Game:
    text = files("ror_missions").joinpath("footprints.json").read_text(encoding="utf-8")
    return cast("dict[str, _Game]", json.loads(text))[name]


def footprint(kind: int) -> tuple[float, float] | None:
    """Return half the width and half the height of what fills its place in Return of Rome."""
    size = _game("rome")["blocks"].get(str(kind))
    return (size[0], size[1]) if size else None


def _open(ground: Ground, carries: Collection[int]) -> list[bool]:
    opened = [kind in carries for kind in ground.terrain]
    height = len(opened) // ground.width
    blocks = _game(ground.game)["blocks"]
    for kind, middle_x, middle_y in ground.things:
        if size := blocks.get(str(kind)):
            for y in range(max(0, round(middle_y - size[1])), min(height, round(middle_y + size[1]))):
                for x in range(max(0, round(middle_x - size[0])), min(ground.width, round(middle_x + size[0]))):
                    opened[y * ground.width + x] = False
    return opened


def _pieces(opened: list[bool], width: int) -> list[int]:
    """Give each open tile the number of its piece."""
    pieces = [CLOSED] * len(opened)
    number = 0
    for start, is_open in enumerate(opened):
        if not is_open or pieces[start] != CLOSED:
            continue
        pieces[start] = number
        todo = [start]
        while todo:
            tile = todo.pop()
            beside = [tile - width, tile + width]
            beside += [tile - 1] if tile % width else []
            beside += [tile + 1] if (tile + 1) % width else []
            for each in beside:
                if 0 <= each < len(opened) and opened[each] and pieces[each] == CLOSED:
                    pieces[each] = number
                    todo.append(each)
        number += 1
    return pieces


def pieces(ground: Ground, how: str) -> list[int]:
    """Give each tile that carries feet ("foot") or ships ("ship") the number of its piece, and the others -1."""
    return _pieces(_open(ground, _game(ground.game)["foot" if how == "foot" else "ship"]), ground.width)


def _apart(one: list[int], other: list[int]) -> Iterator[list[int]]:
    """Give for each piece of one map the sizes of the pieces that the other map makes of it, the largest first."""
    shared: defaultdict[int, Counter[int]] = defaultdict(Counter)
    for here, there in zip(one, other, strict=True):
        if CLOSED not in (here, there):
            shared[here][there] += 1
    for sizes in shared.values():
        if len(large := [size for _, size in sizes.most_common() if size >= SMALLEST]) > 1:
            yield large


def changed_ways(original: Ground, ours: Ground) -> list[str]:
    """Return every large piece that one can no longer reach, or can only reach now."""
    lines: list[str] = []
    for how, name in (("foot", "on foot"), ("ship", "by ship")):
        before, after = (pieces(each, how) for each in (original, ours))
        lines += [f"cut off {name}: pieces of {sizes} tiles were one" for sizes in _apart(before, after)]
        lines += [f"joined {name}: pieces of {sizes} tiles were apart" for sizes in _apart(after, before)]
    return lines
