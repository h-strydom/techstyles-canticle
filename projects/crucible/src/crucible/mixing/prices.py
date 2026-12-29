"""What a piece costs and how an offer is dealt, from `data/prices.json`. All of it is a guess so far."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import cast

FILE = Path(__file__).parent / "data" / "prices.json"


@dataclass(frozen=True)
class Prices:
    """One number or table for each name of the data file."""

    guess: str
    glory: Mapping[str, int]  # by version
    glory_for_a_shard: int
    reroll: int
    swaps_for_a_win: int
    cards: int
    improvements: int  # how many cards of an offer improve what stands, when something can be
    fixed_slots: tuple[str, ...]


def load(path: Path = FILE) -> Prices:
    """Read the prices."""
    raw = cast("dict[str, object]", json.loads(path.read_text(encoding="utf-8")))
    values = {each.name: raw[each.name] for each in fields(Prices)}
    values["fixed_slots"] = tuple(cast("list[str]", values["fixed_slots"]))
    return Prices(**values)  # pyright: ignore[reportArgumentType] the names are those of the class
