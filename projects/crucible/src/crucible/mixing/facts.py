"""What Your Civs shows of a piece beside its card, and the price of its higher versions: `data/pieces.json`."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

FILE = Path(__file__).parent / "data" / "pieces.json"


@dataclass(frozen=True)
class Fact:
    """`said` is the class of a unique unit."""

    tag: str
    said: str = ""


@dataclass(frozen=True)
class Facts:
    """The facts of all pieces."""

    pieces: Mapping[str, Fact]
    prices: Mapping[tuple[str, str], int]  # key and version
    usual: Mapping[str, int]  # by version

    def shards(self, key: str, version: str) -> int:
        """Give the price of a higher version of a piece."""
        return self.prices.get((key, version), self.usual[version])


class _Piece(TypedDict):
    tag: str
    said: NotRequired[str]
    improved: NotRequired[int]
    perfect: NotRequired[int]


class _File(TypedDict):
    shards: dict[str, int]
    pieces: dict[str, _Piece]


def load(path: Path = FILE) -> Facts:
    """Read the facts."""
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    prices = {
        (key, version): price
        for key, each in raw["pieces"].items()
        for version, price in (("improved", each.get("improved")), ("perfect", each.get("perfect")))
        if price is not None
    }
    pieces = {key: Fact(each["tag"], each.get("said", "")) for key, each in raw["pieces"].items()}
    return Facts(pieces, prices, raw["shards"])
