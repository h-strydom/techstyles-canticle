"""Where a player starts with other resources, ages or room than in the original, and why.

start_differences.json is the one list. A test compares it with every built mission, both ways, and the rules documents
show its numbers beside those of the original.
"""

import json
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

type Values = dict[str, int | str]


class _File(TypedDict):
    reasons: dict[str, str]
    everywhere: Values
    missions: dict[str, dict[str, Values]]


@cache
def listed() -> _File:
    text = files("ror_missions").joinpath("start_differences.json").read_text(encoding="utf-8")
    return cast("_File", json.loads(text))


def ours(mission: str, player: int) -> dict[str, int]:
    """Give the values of a player that may differ from the original, under the names that the list uses."""
    found = {**listed()["everywhere"], **listed()["missions"].get(mission, {}).get(str(player), {})}
    return {name: value for name, value in found.items() if isinstance(value, int)}
