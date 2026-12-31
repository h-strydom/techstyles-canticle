"""The feats there are, from `data/feats.json`: what each counts, its steps and what a step pays.

A step is known by the number it asks for, and the save keeps those that were paid. So a step put into the list later
pays once, wherever it stands, and so does one whose number was changed. A new `id` of a feat starts it over.
"""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.melee.pay import Reward

FILE = Path(__file__).parent / "data" / "feats.json"


@dataclass(frozen=True)
class Feat:
    """One feat. `text` has `{}` for the number of a step, and `one` is said instead for the number 1."""

    id: str
    name: str
    counts: str  # a name of `counts.COUNTS`; empty for the feat of a civilization
    text: str
    art: str
    steps: tuple[int, ...]
    kind: str  # what it pays: "glory" or "shards"
    civ: str = ""
    one: str = ""

    def says(self, need: int) -> str:
        """Give the words for a step."""
        return self.one if need == 1 and self.one else self.text.format(f"{need:,}")


@dataclass(frozen=True)
class Book:
    """All feats. Those of the civilizations are alike but for the name."""

    feats: tuple[Feat, ...]
    civ_steps: tuple[int, ...]
    glory: tuple[int, ...]  # pay of the first step, the second and so on, of every feat that pays Glory
    shards: tuple[int, ...]  # and of the feat of a civilization

    def civ(self, civ: str) -> Feat:
        """Give the feat of one civilization."""
        return Feat(f"civ:{civ}", civ, "", "Win {} battles with them", "", self.civ_steps, "shards", civ, "Win once")

    def every(self, civs: Iterable[str]) -> tuple[Feat, ...]:
        """Give all feats, with those of these civilizations."""
        return (*self.feats, *map(self.civ, civs))

    def reward(self, feat: Feat, place: int) -> Reward:
        """Say what the step at this place pays. A list that was shortened pays its last amount."""
        ladder = self.shards if feat.civ else self.glory
        return Reward(feat.kind, ladder[min(place, len(ladder) - 1)], feat.civ)


class _Feat(TypedDict):
    id: str
    name: str
    counts: str
    text: str
    one: NotRequired[str]
    art: str
    steps: list[int]


class _File(TypedDict):
    glory: list[int]
    shards: list[int]
    civ_steps: list[int]
    feats: list[_Feat]


def load(path: Path = FILE) -> Book:
    """Read the feats."""
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    feats = tuple(
        Feat(
            each["id"],
            each["name"],
            each["counts"],
            each["text"],
            each["art"],
            tuple(each["steps"]),
            "glory",
            one=each.get("one", ""),
        )
        for each in raw["feats"]
    )
    return Book(feats, tuple(raw["civ_steps"]), tuple(raw["glory"]), tuple(raw["shards"]))


BOOK = load()
