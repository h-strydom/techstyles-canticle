"""Reads the battles of the past back from the save file."""

from typing import NotRequired, TypedDict

from crucible.melee.fought import Fought, Swapped, Taken, Worn
from crucible.melee.items import RARITIES
from crucible.melee.model import Item
from crucible.melee.pay import Reward
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.stored import StoredRolled, rolled
from crucible.report import Tally


class StoredItem(TypedDict):
    """An item as it stands in the file."""

    seed: int
    difficulty: str
    potential: int
    id: NotRequired[str]  # nor one from before there was a list
    rarity: NotRequired[str]


class _Reward(TypedDict):
    kind: str
    amount: int
    civ: str
    item: StoredItem | None
    by: int | None
    sure: NotRequired[bool]  # nor one from before the sure draw was marked


class _Swapped(TypedDict):
    base: str
    piece: str
    version: str


class _Worn(TypedDict):
    item: str
    rarity: str


class StoredTaken(TypedDict):
    """What a battle had besides its roll."""

    civ: str
    swaps: list[_Swapped]
    map: str
    king_draws: NotRequired[int]
    worn: NotRequired[list[_Worn]]  # nor one from before there were items
    lost: NotRequired[str]  # nor one from before the Crown Shop


class _Tally(TypedDict):
    numbers: dict[str, int]
    course: dict[str, list[int | None]]


class StoredFought(TypedDict):
    """A battle of the past. What a later version adds has to be `NotRequired`."""

    rolled: StoredRolled
    taken: StoredTaken
    won: bool
    played: str
    defeated: list[bool]
    paid: list[_Reward]
    report: int
    length: NotRequired[int | None]
    players: list[_Tally]
    run: NotRequired[int]
    cleared: NotRequired[bool]
    easiest: NotRequired[str]
    played_on: NotRequired[str]


def item(raw: StoredItem) -> Item:
    """Convert an item."""
    name, rarity = str(raw.get("id", "")), str(raw.get("rarity", ""))
    if rarity and rarity not in RARITIES:
        raise ValueError(f"No rarity {rarity}.")
    return Item(int(raw["seed"]), str(raw["difficulty"]), int(raw["potential"]), name, rarity)


def taken(raw: StoredTaken) -> Taken:
    """Convert what a battle had besides its roll."""
    swaps = tuple(Swapped(str(s["base"]), str(s["piece"]), str(s["version"])) for s in raw["swaps"])
    worn = tuple(Worn(str(w["item"]), str(w["rarity"])) for w in raw.get("worn", []))
    return Taken(str(raw["civ"]), swaps, str(raw["map"]), int(raw.get("king_draws", 0)), worn, str(raw.get("lost", "")))


def _reward(raw: _Reward) -> Reward:
    found, by = raw["item"], raw["by"]
    return Reward(
        str(raw["kind"]),
        int(raw["amount"]),
        str(raw["civ"]),
        item(found) if found else None,
        None if by is None else int(by),
        bool(raw.get("sure", False)),
    )


def _tally(raw: _Tally) -> Tally:
    return Tally(
        {str(name): int(value) for name, value in raw["numbers"].items()},
        {
            str(name): tuple(None if value is None else int(value) for value in values)
            for name, values in raw["course"].items()
        },
    )


def _difficulty(raw: str) -> str:
    if raw not in ("", *DIFFICULTIES):
        raise ValueError(f"No difficulty {raw}.")
    return raw


def fought(raw: StoredFought) -> Fought:
    """Convert each value, as for all of the save."""
    length = raw.get("length")
    return Fought(
        rolled=rolled(raw["rolled"]),
        taken=taken(raw["taken"]),
        won=bool(raw["won"]),
        played=str(raw["played"]),
        defeated=tuple(bool(each) for each in raw["defeated"]),
        paid=tuple(_reward(each) for each in raw["paid"]),
        report=int(raw["report"]),
        length=None if length is None else int(length),
        players=tuple(_tally(each) for each in raw["players"]),
        run=int(raw.get("run", 0)),
        cleared=bool(raw.get("cleared", False)),
        easiest=_difficulty(raw.get("easiest", "")),
        played_on=_difficulty(raw.get("played_on", "")),
    )
