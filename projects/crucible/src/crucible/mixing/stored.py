"""Reads mixing back from the save file."""

from typing import TypedDict

from crucible.civs.model import VERSIONS
from crucible.mixing.model import Deal, Mix, Mixing, Swap


class _Swap(TypedDict):
    base: str
    piece: str


class _Mix(TypedDict):
    civ: str
    swaps: list[_Swap]


class _Deal(TypedDict):
    piece: str
    version: str


class StoredMixing(TypedDict):
    """Mixing as it stands in the file."""

    seed: int
    mixes: list[_Mix]
    current: int
    owned: dict[str, str]
    offer: list[_Deal]
    number: int
    swaps_used: int


def _version(value: str) -> str:
    if value not in VERSIONS:
        raise ValueError(f"No version {value}.")
    return value


def mixing(raw: StoredMixing) -> Mixing:
    """Convert each value, so that a wrong one is found when the save is read."""
    mixes = tuple(
        Mix(str(each["civ"]), tuple(Swap(str(s["base"]), str(s["piece"])) for s in each["swaps"]))
        for each in raw["mixes"]
    )
    current = int(raw["current"])
    if not 0 <= current <= max(len(mixes) - 1, 0):
        raise ValueError("No mix of this number.")
    return Mixing(
        seed=int(raw["seed"]),
        mixes=mixes,
        current=current,
        owned={str(key): _version(value) for key, value in raw["owned"].items()},
        offer=tuple(Deal(str(each["piece"]), _version(each["version"])) for each in raw["offer"]),
        number=int(raw["number"]),
        swaps_used=int(raw["swaps_used"]),
    )
