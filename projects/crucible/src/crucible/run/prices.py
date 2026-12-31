"""The shape of a run and what it pays, from `data/run.json`. All of it is a guess so far."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

FILE = Path(__file__).parent / "data" / "run.json"


@dataclass(frozen=True)
class Rung:
    """What one of the battles is rolled from."""

    players: tuple[int, ...]
    potential: int = 0
    rule: bool = False  # it takes a possibility
    boss: bool = False


@dataclass(frozen=True)
class Boss:
    """A strong enemy with one clear rule of his own: a goal and a Curse that the game can give today."""

    id: str
    name: str
    goal: str
    curse: str


@dataclass(frozen=True)
class RunPrices:
    """The data of a run."""

    rungs: tuple[Rung, ...]
    rise: float  # how much more each battle weighs at least than the one before
    tries: int  # rolls per battle before the run counts as one that cannot be filled
    pay_percent: int  # of what the Grand Melee pays for the same battle
    cards: int  # after a win
    losses_to_end: int
    crowns: Mapping[str, int]  # of a cleared run, by the easiest difficulty that was played
    bosses: tuple[Boss, ...]


class _Rung(TypedDict):
    players: list[int]
    potential: int
    rule: NotRequired[bool]
    boss: NotRequired[bool]


class _Boss(TypedDict):
    id: str
    name: str
    goal: str
    curse: str


class _File(TypedDict):
    rungs: list[_Rung]
    rise: float
    tries: int
    pay_percent: int
    cards: int
    losses_to_end: int
    crowns: dict[str, int]
    bosses: list[_Boss]


def load(path: Path = FILE) -> RunPrices:
    """Read the data of a run."""
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    rungs = tuple(
        Rung(tuple(each["players"]), each["potential"], each.get("rule", False), each.get("boss", False))
        for each in raw["rungs"]
    )
    bosses = tuple(Boss(**each) for each in raw["bosses"])
    return RunPrices(
        rungs, raw["rise"], raw["tries"], raw["pay_percent"], raw["cards"], raw["losses_to_end"], raw["crowns"], bosses
    )
