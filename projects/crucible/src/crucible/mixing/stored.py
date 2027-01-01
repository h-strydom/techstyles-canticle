"""Reads the player's civilizations back from the save file."""

from typing import NotRequired, TypedDict

from crucible.civs.model import AGES, VERSIONS
from crucible.mixing.model import Mix, Mixing, Moved, Swap, Taken


class _Swap(TypedDict):
    base: str
    piece: str


class _Moved(TypedDict):
    base: str
    age: str


class _Taken(TypedDict):
    base: str
    version: str


class _Mix(TypedDict):
    civ: str
    swaps: list[_Swap]
    moved: list[_Moved]
    versions: NotRequired[list[_Taken]]  # A save from before has none: all stands in Normal.
    added: NotRequired[list[str]]  # nor one from before the Crown Shop these three
    twice: NotRequired[str]
    lost: NotRequired[str]


class StoredMixing(TypedDict):
    """Mixing as it stands in the file."""

    civ: str
    main: NotRequired[str]
    mixes: list[_Mix]
    raised: dict[str, str]
    beaten: dict[str, str]
    unlocked: list[str]


def _one_of(value: str, known: tuple[str, ...]) -> str:
    if value not in known:
        raise ValueError(f"No {value} among {', '.join(known)}.")
    return value


def _mix(raw: _Mix) -> Mix:
    return Mix(
        str(raw["civ"]),
        tuple(Swap(str(s["base"]), str(s["piece"])) for s in raw["swaps"]),
        tuple(Moved(str(m["base"]), _one_of(m["age"], AGES)) for m in raw["moved"]),
        tuple(Taken(str(t["base"]), _one_of(t["version"], VERSIONS)) for t in raw.get("versions", [])),
        tuple(str(key) for key in raw.get("added", [])),
        str(raw.get("twice", "")),
        str(raw.get("lost", "")),
    )


def _versions(raw: dict[str, str]) -> dict[str, str]:
    return {str(key): _one_of(value, VERSIONS) for key, value in raw.items()}


def mixing(raw: StoredMixing) -> Mixing:
    """Convert each value, so that a wrong one is found when the save is read."""
    return Mixing(
        civ=str(raw["civ"]),
        main=str(raw.get("main", "")),
        mixes=tuple(_mix(each) for each in raw["mixes"]),
        raised=_versions(raw["raised"]),
        beaten=_versions(raw["beaten"]),
        unlocked=tuple(str(each) for each in raw["unlocked"]),
    )
