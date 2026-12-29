"""Who stands otherwise than in the original, and why. alliances.json names each case, and the only place for it.

A line reads "2>1 neutral ally": player 2 sees player 1 as neutral in the original and as an ally here at the start.
"1>2 later enemy" is a stance that a trigger sets in the course of the mission, which the original never does.
`tests/test_alliances.py` holds the lines against the built files.
"""

import json
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast


class _Named(TypedDict):
    reasons: dict[str, str]
    missions: dict[str, dict[str, list[str]]]  # Mission: reason: lines.
    one_sided: dict[str, list[str]]  # Mission: pairs such as "1-2" who do not see each other alike at the start.


@cache
def _named() -> _Named:
    return cast("_Named", json.loads(files("ror_missions").joinpath("alliances.json").read_text(encoding="utf-8")))


def lines(mission: str) -> dict[str, str]:
    """Give each line of a mission with the reason for it."""
    reasons = _named()["reasons"]
    return {line: reasons[why] for why, his in _named()["missions"].get(mission, {}).items() for line in his}


def one_sided(mission: str) -> set[tuple[int, int]]:
    pairs = (pair.split("-") for pair in _named()["one_sided"].get(mission, []))
    return {(int(one), int(other)) for one, other in pairs}


def missions_named() -> set[str]:
    return set(_named()["missions"]) | set(_named()["one_sided"])
