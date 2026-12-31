"""Where each civilization comes from, and what it is known for, from `data/origins.json`.

Both are the owner's own words for the game, taken over from his older Crucible.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from typing import cast

from crucible.civs.load import DATA

FILE = DATA / "origins.json"


@dataclass(frozen=True)
class Origin:
    """The region of a civilization, and one or two kinds of play."""

    region: str
    kinds: tuple[str, ...]

    @property
    def line(self) -> str:
        """Say both on one line."""
        return f"{' & '.join(self.kinds)} · {self.region}"


@cache
def origins() -> Mapping[str, Origin]:
    """Give the origin of every civilization by its name."""
    raw = cast("dict[str, dict[str, object]]", json.loads(FILE.read_text(encoding="utf-8")))
    return {civ: Origin(str(each["region"]), tuple(cast("list[str]", each["kinds"]))) for civ, each in raw.items()}
