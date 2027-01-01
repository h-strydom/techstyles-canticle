"""The themes of the Crucible, from `data/themes.json`. A run has one, and all of it follows from the theme.

A theme says whom you fight, what holds in all five battles, which curses come on top from battle to battle, and the
boss. Nothing else is rolled onto a battle, so that no battle asks for the opposite of those before it.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

FILE = Path(__file__).parent / "data" / "themes.json"


@dataclass(frozen=True)
class Curse:
    """A curse at a level."""

    id: str
    level: int = 1


@dataclass(frozen=True)
class Boss:
    """The strong enemy of the last battle, with a goal and curses of his own."""

    id: str
    name: str
    goal: str
    curses: tuple[Curse, ...]


@dataclass(frozen=True)
class Answer:
    """One kind of thing that a player can bring against a theme. `common` says that every civilization can."""

    kind: str
    text: str
    common: bool


@dataclass(frozen=True)
class Theme:
    """One theme. `holds` are modifiers that stand in all five battles, `curses` what each battle adds."""

    id: str
    name: str
    says: str
    holds: tuple[str, ...]
    dials: Mapping[str, tuple[str, ...]]  # of every map: the values that a dial may have
    civs: Mapping[str, str]  # civilization to the reason why it fits
    pieces: Mapping[str, str]  # civilization to its piece that the reason rests on
    curses: tuple[tuple[Curse, ...], ...]
    boss: Boss
    answers: tuple[Answer, ...]


class _Curse(TypedDict):
    id: str
    level: int


class _Boss(TypedDict):
    id: str
    name: str
    goal: str
    curses: list[_Curse]


class _Civ(TypedDict):
    civ: str
    piece: str
    why: str


class _Answer(TypedDict):
    kind: str
    common: bool
    text: str


class _Theme(TypedDict):
    id: str
    name: str
    says: str
    holds: list[str]
    dials: dict[str, list[str]]
    civs: list[_Civ]
    curses: list[list[_Curse]]
    boss: _Boss
    answers: list[_Answer]


class _File(TypedDict):
    themes: list[_Theme]


def _curses(raw: list[_Curse]) -> tuple[Curse, ...]:
    return tuple(Curse(each["id"], each["level"]) for each in raw)


def _theme(raw: _Theme) -> Theme:
    boss = raw["boss"]
    return Theme(
        id=raw["id"],
        name=raw["name"],
        says=raw["says"],
        holds=tuple(raw["holds"]),
        dials={name: tuple(values) for name, values in raw["dials"].items()},
        civs={each["civ"]: each["why"] for each in raw["civs"]},
        pieces={each["civ"]: each["piece"] for each in raw["civs"]},
        curses=tuple(_curses(each) for each in raw["curses"]),
        boss=Boss(boss["id"], boss["name"], boss["goal"], _curses(boss["curses"])),
        answers=tuple(Answer(each["kind"], each["text"], each["common"]) for each in raw["answers"]),
    )


def load(path: Path = FILE) -> tuple[Theme, ...]:
    """Read the themes."""
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    return tuple(_theme(each) for each in raw["themes"])
