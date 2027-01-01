"""Reads a run back from the save file."""

from typing import NotRequired, TypedDict

from crucible.melee.prices import DIFFICULTIES
from crucible.melee.stored import StoredChosen, StoredRolled, chosen, rolled
from crucible.mixing.stored import StoredMixing, mixing
from crucible.run import themes
from crucible.run.model import Run


class StoredRun(TypedDict):
    """A run as it stands in the file."""

    seed: int
    theme: NotRequired[str]  # a run from before the themes has none
    upgrades: NotRequired[dict[str, int]]
    worn: NotRequired[list[list[str]]]
    swaps: NotRequired[int]
    rethemes: NotRequired[int]
    struck: NotRequired[list[str]]
    banned: NotRequired[list[str]]
    all_in: NotRequired[int]
    more: NotRequired[int]
    gone: NotRequired[list[str]]
    redone: NotRequired[list[int]]
    extra_boons: NotRequired[int]
    battles: list[StoredRolled]
    stage: int
    started: bool
    mark: int
    mixing: StoredMixing
    cards: list[StoredChosen]
    picks: list[StoredChosen]
    easiest: str
    lost: int


def run(raw: StoredRun) -> Run | None:
    """Convert each value, so that a wrong one is found when the save is read.

    A run without a theme that there is, such as one from before the themes, is no run any more: it stays due, and a
    new one is rolled when it is opened.
    """
    theme = str(raw.get("theme", ""))
    if theme not in {each.id for each in themes.load()}:
        return None
    battles = tuple(rolled(each) for each in raw["battles"])
    stage, mix = int(raw["stage"]), mixing(raw["mixing"])
    easiest = str(raw["easiest"])
    if easiest not in ("", *DIFFICULTIES) or not 0 <= stage < len(battles) or (raw["started"] and not mix.mixes):
        raise ValueError("No run of this game.")
    return Run(
        seed=int(raw["seed"]),
        theme=theme,
        battles=battles,
        stage=stage,
        started=bool(raw["started"]),
        mark=int(raw["mark"]),
        mixing=mix,
        cards=chosen(raw["cards"]),
        picks=chosen(raw["picks"]),
        easiest=easiest,
        lost=int(raw["lost"]),
        upgrades={str(name): int(level) for name, level in raw.get("upgrades", {}).items()},
        swaps=int(raw.get("swaps", 0)),
        worn=tuple((str(name), str(rarity)) for name, rarity in raw.get("worn", [])),
        rethemes=int(raw.get("rethemes", 0)),
        struck=tuple(map(str, raw.get("struck", []))),
        banned=tuple(map(str, raw.get("banned", []))),
        all_in=int(raw.get("all_in", 0)),
        more=int(raw.get("more", 0)),
        gone=tuple(map(str, raw.get("gone", []))),
        redone=tuple(map(int, raw.get("redone", []))),
        extra_boons=int(raw.get("extra_boons", 0)),
    )
