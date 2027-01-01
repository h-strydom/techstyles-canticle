"""What each boon of a run is called in a pick and in the hand, and the picture of the game that stands for it.

A common boon is named in the pool by what it does, which the Grand Melee shows; a run gives it a name of its own.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import TypedDict, cast

FILE = Path(__file__).parent / "data" / "titles.json"


# Stands for a boon that has no picture of its own, such as one of sample data or of an older save.
ANY_ART = "boons/unique"


@dataclass(frozen=True)
class Title:
    """A name, and a picture as its folder and name among the borrowed art."""

    title: str
    art: str


class _Title(TypedDict):
    title: str
    art: str


@cache
def titles() -> Mapping[str, Title]:
    """Give the name and picture of each boon."""
    raw = cast("dict[str, _Title]", json.loads(FILE.read_text(encoding="utf-8")))
    return {key: Title(each["title"], each["art"]) for key, each in raw.items()}
