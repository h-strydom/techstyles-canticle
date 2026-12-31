"""The missions that the owner has approved. Their opponents stay as they are until the owner says otherwise."""

import json
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast


class Approval(TypedDict):
    date: str
    version: int
    reason: str
    scripts: dict[str, str]  # The number of each opponent and the SHA-256 of his script in that version.
    could_have_siege: NotRequired[list[str]]  # Who could have siege weapons for a wall and gets none (siege.py).


@cache
def approved() -> dict[str, Approval]:
    """Give each approved mission. Its landings keep the pace of that version (loading.py)."""
    text = files("ror_missions").joinpath("approved.json").read_text(encoding="utf-8")
    return cast("dict[str, Approval]", json.loads(text))
