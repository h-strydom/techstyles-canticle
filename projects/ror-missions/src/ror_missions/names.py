"""English names for the numbers of AoE1 DE.

names.json holds what the missions that we work on use. A number without a name shows as a number.
"""

import json
from functools import cache
from importlib.resources import files
from typing import cast


@cache
def _names() -> dict[str, dict[str, str]]:
    text = files("ror_missions").joinpath("names.json").read_text(encoding="utf-8")
    return cast("dict[str, dict[str, str]]", json.loads(text))


def object_name(kind: int) -> str:
    return _names()["objects"].get(str(kind), f"object {kind}")


def has_name(kind: int) -> bool:
    return str(kind) in _names()["objects"]


def terrain_name(kind: int) -> str:
    return _names()["terrain"].get(str(kind), f"terrain {kind}")


def civilization_name(kind: int) -> str:
    return _names()["civilizations"].get(str(kind), f"civilization {kind}")


def differences() -> dict[str, str]:
    """What has no counterpart in Return of Rome, and what we do instead."""
    return _names()["differs"]
