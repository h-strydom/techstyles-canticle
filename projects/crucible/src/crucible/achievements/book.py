"""The achievements there are, from `data/achievements.json`."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.civs.load import effect
from crucible.civs.model import Effect

FILE = Path(__file__).parent / "data" / "achievements.json"


@dataclass(frozen=True)
class Buff:
    """What one achievement gives: levels of no kind, but the number itself, on top of an upgrade or on its own.

    `upgrades` and `effects` act in a battle. `boons`, `crowns` and `swaps` act in the menus alone.
    """

    upgrades: Mapping[str, int] = field(default_factory=dict[str, int])
    effects: tuple[Effect, ...] = ()
    boons: int = 0  # to pick from after each win of a run
    crowns: int = 0  # for each finished run
    swaps: int = 0  # pieces that Your Civs lets swap


@dataclass(frozen=True)
class Achievement:
    """One achievement. `tier` goes from 0, easy, to 3, extreme. `needs` are numbers that the game has to tell."""

    id: str
    name: str
    tier: int
    text: str
    art: str
    says: str  # the buff, in words
    buff: Buff
    needs: tuple[str, ...] = ()
    run: bool = False  # it asks for a Crucible run
    seen: str = ""


class _Entry(TypedDict):
    id: str
    name: str
    tier: int
    text: str
    art: str
    buff: str
    needs: NotRequired[list[str]]
    run: NotRequired[bool]
    seen: NotRequired[str]
    upgrade: NotRequired[dict[str, int]]
    effects: NotRequired[list[dict[str, object]]]
    boons: NotRequired[int]
    crowns: NotRequired[int]
    swaps: NotRequired[int]


def _achievement(raw: _Entry) -> Achievement:
    buff = Buff(
        raw.get("upgrade", {}),
        tuple(map(effect, raw.get("effects", []))),
        raw.get("boons", 0),
        raw.get("crowns", 0),
        raw.get("swaps", 0),
    )
    return Achievement(
        raw["id"],
        raw["name"],
        raw["tier"],
        raw["text"],
        raw["art"],
        raw["buff"],
        buff,
        tuple(raw.get("needs", ())),
        raw.get("run", False),
        raw.get("seen", ""),
    )


@cache
def achievements() -> tuple[Achievement, ...]:
    """Give every achievement, in the order of the data."""
    raw = cast("dict[str, list[_Entry]]", json.loads(FILE.read_text(encoding="utf-8")))
    return tuple(map(_achievement, raw["achievements"]))
