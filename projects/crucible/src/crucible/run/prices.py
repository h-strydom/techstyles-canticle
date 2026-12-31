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
    boss: bool = False


@dataclass(frozen=True)
class RunPrices:
    """The data of a run."""

    rungs: tuple[Rung, ...]
    rise: float  # how much more each battle weighs at least than the one before
    tries: int  # rolls per battle before the run counts as one that cannot be filled
    pay_percent: int  # of what the Grand Melee pays for the same battle
    wild_percent: int  # of the picks that hold a wild boon
    crowns: Mapping[str, int]  # of a cleared run, by the easiest difficulty that was played
    upgrades: Mapping[str, tuple[int, ...]]  # for each Crown upgrade, what each level of it allows

    def allowed(self, levels: Mapping[str, int], name: str) -> int:
        """Give what a player with these levels may do. A level that is not there counts as the highest one."""
        steps = self.upgrades[name]
        return steps[min(max(levels.get(name, 0), 0), len(steps) - 1)]


class _Rung(TypedDict):
    players: list[int]
    potential: int
    boss: NotRequired[bool]


class _File(TypedDict):
    rungs: list[_Rung]
    rise: float
    tries: int
    pay_percent: int
    crowns: dict[str, int]
    wild_percent: int
    upgrades: dict[str, list[int]]


def load(path: Path = FILE) -> RunPrices:
    """Read the data of a run."""
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    rungs = tuple(Rung(tuple(each["players"]), each["potential"], each.get("boss", False)) for each in raw["rungs"])
    upgrades = {name: tuple(steps) for name, steps in raw["upgrades"].items()}
    return RunPrices(rungs, raw["rise"], raw["tries"], raw["pay_percent"], raw["wild_percent"], raw["crowns"], upgrades)
