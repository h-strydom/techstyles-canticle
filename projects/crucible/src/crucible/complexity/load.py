"""Reads the costs of the pieces, the rooms of the civilizations and what they were worked out from."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

DATA = Path(__file__).parent / "data"


@dataclass(frozen=True)
class Prices:
    """`lacks` is how much of the common tree a civilization goes without, from which its room follows."""

    costs: Mapping[str, int]  # By the key of the piece.
    rooms: Mapping[str, int]  # By civilization, without upgrades.
    lacks: Mapping[str, int]
    extras: Mapping[str, Mapping[str, int]]  # What a higher version takes on top, by piece and version.


@dataclass(frozen=True)
class Correction:
    """A cost set by hand."""

    cost: int
    reason: str


class _Room(TypedDict):
    lacks: int
    room: int


class _Rooms(TypedDict):
    version: str
    civs: dict[str, _Room]


class _Correction(TypedDict):
    cost: int
    reason: str


def _read(name: str) -> object:
    return cast("object", json.loads((DATA / name).read_text(encoding="utf-8")))


def load_shards() -> dict[str, int]:
    """Give the price in shards that each bonus and technology had in the older Crucible of the owner."""
    return cast("dict[str, int]", _read("shards.json"))


def _corrections(name: str) -> dict[str, Correction]:
    found = cast("dict[str, _Correction]", _read(name))
    return {key: Correction(each["cost"], each["reason"]) for key, each in found.items()}


def load_corrections() -> dict[str, Correction]:
    return _corrections("corrections.json")


def load_extra_corrections() -> dict[str, Correction]:
    """Give the extras set by hand, by "piece:version"."""
    return _corrections("extra_corrections.json")


def load() -> Prices:
    rooms = cast("_Rooms", _read("rooms.json"))["civs"]
    return Prices(
        cast("dict[str, int]", _read("costs.json")),
        {civ: each["room"] for civ, each in rooms.items()},
        {civ: each["lacks"] for civ, each in rooms.items()},
        cast("dict[str, dict[str, int]]", _read("extras.json")),
    )
