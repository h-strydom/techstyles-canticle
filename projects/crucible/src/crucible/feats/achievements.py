"""Achievements: a condition on the battles that are kept, in four tiers. Their buffs are not built (#4404).

A condition on a number holds only for a battle that recorded it. Not here, because the save does not keep what they
ask: buying at the Market, the battles of a Crucible run, and who the nemesis is.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

from crucible.feats.book import BOOK
from crucible.feats.counts import mine
from crucible.goals import KING
from crucible.melee.fought import Fought
from crucible.melee.model import Side
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save

FILE = Path(__file__).parent / "data" / "achievements.json"

_IMPERIAL = 3  # the number of this age in the game
_FEW_LOST = 40
_QUICK = 25 * 60  # game seconds


@dataclass(frozen=True)
class Achievement:
    """One achievement. `tier` goes from 0, easy, to 3, extreme."""

    id: str
    name: str
    tier: int
    text: str
    art: str


def _number(fought: Fought, name: str, test: Callable[[int], bool]) -> bool:
    found = mine(fought).get(name)
    return found is not None and test(found)


def _at_least(fought: Fought, difficulty: str) -> bool:
    return DIFFICULTIES.index(fought.rolled.difficulty) >= DIFFICULTIES.index(difficulty)


def _against(fought: Fought, enemies: int) -> bool:
    return len(fought.rolled.enemies) >= enemies


def _three_curses(fought: Fought) -> bool:
    fallen = zip(fought.rolled.enemies, fought.defeated, strict=False)
    return any(fell and len(enemy.curses) >= 3 for enemy, fell in fallen)  # noqa: PLR2004 as the name says


# Each asks for a win, but for the one about a single enemy.
_WON: Mapping[str, Callable[[Fought], bool]] = {
    "untouched": lambda f: _number(f, "buildings_lost", lambda n: n == 0),
    "frugal": lambda f: _number(f, "units_lost", lambda n: n < _FEW_LOST),
    "common_folk": lambda f: _number(f, "most_unique_units", lambda n: n == 0),
    "royal_hunt": lambda f: f.rolled.goal == KING.id,
    "faithful": lambda f: _number(f, "relics", lambda n: n > 0),
    "two_fronts": lambda f: _against(f, 3),
    "lightning": lambda f: f.length is not None and f.length <= _QUICK and _at_least(f, "moderate"),
    "late_to_the_feast": lambda f: _number(f, "age", lambda n: n < _IMPERIAL),
    "one_against_all": lambda f: _against(f, 7),
    "against_the_world": lambda f: _against(f, 7) and f.rolled.side is Side.ALONE and _at_least(f, "extreme"),
}


# The number of the game that a condition asks, for those that ask one.
NEEDS: Mapping[str, str] = {
    "untouched": "buildings_lost",
    "frugal": "units_lost",
    "common_folk": "most_unique_units",
    "faithful": "relics",
    "late_to_the_feast": "age",
}


def _holds(name: str, save: Save) -> bool:
    if name == "first_crown":
        return save.runs_finished > 0
    if name == "accursed":
        return any(map(_three_curses, save.battles))
    return any(each.won and _WON[name](each) for each in save.battles)


class _Entry(TypedDict):
    id: str
    name: str
    tier: int
    text: str
    art: str


def load(path: Path = FILE) -> tuple[Achievement, ...]:
    """Read the achievements."""
    return tuple(Achievement(**each) for each in cast("list[_Entry]", json.loads(path.read_text(encoding="utf-8"))))


ACHIEVEMENTS = load()


def done(save: Save, seen: frozenset[str] = BOOK.seen) -> frozenset[str]:
    """Name the achievements that a battle of this save has met. `seen` names the numbers that may be used."""
    known = (*seen, "")
    return frozenset(each.id for each in ACHIEVEMENTS if NEEDS.get(each.id, "") in known and _holds(each.id, save))
