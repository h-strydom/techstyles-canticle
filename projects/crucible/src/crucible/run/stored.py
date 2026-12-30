"""Reads a run back from the save file."""

from typing import TypedDict

from crucible.civs.model import VERSIONS
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.stored import StoredChosen, StoredRolled, chosen, rolled
from crucible.mixing.stored import StoredMixing, mixing
from crucible.run.model import Card, Run


class _Card(TypedDict):
    boon: StoredChosen | None
    piece: str
    version: str
    base: str


class StoredRun(TypedDict):
    """A run as it stands in the file."""

    seed: int
    boss: str
    battles: list[StoredRolled]
    stage: int
    started: bool
    mark: int
    mixing: StoredMixing
    cards: list[_Card]
    picks: list[_Card]
    easiest: str
    lost: int


def _card(raw: _Card) -> Card:
    version = str(raw["version"])
    if version and version not in VERSIONS:
        raise ValueError(f"No version {version}.")
    boon = chosen([raw["boon"]])[0] if raw["boon"] else None
    return Card(boon, str(raw["piece"]), version, str(raw["base"]))


def run(raw: StoredRun) -> Run:
    """Convert each value, so that a wrong one is found when the save is read."""
    battles = tuple(rolled(each) for each in raw["battles"])
    stage, mix = int(raw["stage"]), mixing(raw["mixing"])
    easiest = str(raw["easiest"])
    if easiest not in ("", *DIFFICULTIES) or not 0 <= stage < len(battles) or (raw["started"] and not mix.mixes):
        raise ValueError("No run of this game.")
    return Run(
        seed=int(raw["seed"]),
        boss=str(raw["boss"]),
        battles=battles,
        stage=stage,
        started=bool(raw["started"]),
        mark=int(raw["mark"]),
        mixing=mix,
        cards=tuple(_card(each) for each in raw["cards"]),
        picks=tuple(_card(each) for each in raw["picks"]),
        easiest=easiest,
        lost=int(raw["lost"]),
    )
