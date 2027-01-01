"""The feats there are, from `data/feats.json`: what each counts, its steps and what a step pays.

A step is known by the number it asks for, and the save keeps those that were paid. So a step put into the list later
pays once, wherever it stands, and so does one whose number was changed. A new `id` of a feat starts it over.
"""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.civs.model import Proof
from crucible.civs.offer import fault
from crucible.feats.counts import NEEDS
from crucible.melee.pay import Reward
from crucible.results import results_folder

FILE = Path(__file__).parent / "data" / "feats.json"
NUMBERS = FILE.with_name("numbers.json")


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
    """All feats. Those of the civilizations are alike but for the name.

    A feat of a number that no match has shown is not there: it is not shown and pays nothing until one has.
    """

    feats: tuple[Feat, ...]
    civ_steps: tuple[int, ...]
    glory: tuple[int, ...]  # pay of the first step, the second and so on, of every feat that pays Glory
    shards: tuple[int, ...]  # and of the feat of a civilization
    seen: frozenset[str] = frozenset()  # the numbers of the game that a match has shown

    def civ(self, civ: str) -> Feat:
        """Give the feat of one civilization."""
        return Feat(
            f"civ:{civ}", civ, "", "Win {} battles with them", "", self.civ_steps, "shards", civ, "Win with them once"
        )

    def every(self, civs: Iterable[str]) -> tuple[Feat, ...]:
        """Give all feats that can be counted, with those of these civilizations."""
        shown = (each for each in self.feats if NEEDS.get(each.counts, "") in (*self.seen, ""))
        return (*shown, *map(self.civ, civs))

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


class _Number(TypedDict):
    proof: NotRequired[dict[str, str]]


class _Numbers(TypedDict):
    numbers: dict[str, _Number]


def proofs(path: Path = NUMBERS) -> dict[str, Proof]:
    """Give the proof of each number of the game that names one."""
    numbers = cast("_Numbers", json.loads(path.read_text(encoding="utf-8")))["numbers"]
    return {
        name: Proof(proof.get("results", ""), proof.get("match", ""), "")
        for name, each in numbers.items()
        if (proof := each.get("proof"))
    }


def _seen(repository: Path, path: Path) -> frozenset[str]:
    """Name the numbers that a written result shows."""
    return frozenset(name for name, proof in proofs(path).items() if not fault(proof, None, repository))


class _File(TypedDict):
    glory: list[int]
    shards: list[int]
    civ_steps: list[int]
    feats: list[_Feat]


def load(path: Path = FILE, numbers: Path = NUMBERS, repository: Path | None = None) -> Book:
    """Read the feats. `repository` is where the result files of the proofs are."""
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
    seen = _seen(repository or results_folder(), numbers)
    return Book(feats, tuple(raw["civ_steps"]), tuple(raw["glory"]), tuple(raw["shards"]), seen)


BOOK = load()
