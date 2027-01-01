"""Items: what one does at each rarity, which can be offered, and what a draw, wearing and improving change.

The list and its numbers are in `data/items.json`. An item without a rarity was not found. A unique has no rarities: it
is found once and cannot be improved. A player is offered an item only with a proof for every rarity, as everything
else (`offered`). The test bench takes each item as a piece "item/<id>" with its rarities as versions (`with_items`),
and writes its proofs to `civs/data/proofs/item.json`.
"""

import json
import random
from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from functools import cache
from pathlib import Path
from typing import TypedDict, cast

from crucible.civs.costs import changes_nothing
from crucible.civs.load import DATA, Catalogue, effect
from crucible.civs.load import load as civs
from crucible.civs.model import Effect, Piece, Proof
from crucible.civs.offer import proof_fault
from crucible.give.able import why_not

FILE = Path(__file__).parent / "data" / "items.json"
PROOFS = DATA / "proofs" / "item.json"
CIV = "Item"  # What the bench calls the owner of the items, so that a piece of theirs is "item/<id>".
UNIQUE = "unique"
RARITIES = ("normal", "magic", "rare", "epic", "legendary", UNIQUE)
LINES = {rarity: more for more, rarity in enumerate(RARITIES[:-1])}  # the lines besides the main one


@dataclass(frozen=True)
class Line:
    """One thing that an item does: how it is said, its value at each step, and what gives it."""

    says: str
    values: tuple[int, ...]
    effects: tuple[Mapping[str, object], ...]


@dataclass(frozen=True)
class Item:
    """One item of the list. A unique has `costs` and no lines."""

    id: str
    name: str
    group: str  # "army", "realm" or "unique"
    type: str
    main: Line
    lines: tuple[Line, ...] = ()  # those of the higher rarities, from Magic on
    costs: str = ""
    proofs: Mapping[str, Proof] = field(default_factory=dict[str, Proof])  # by rarity

    @property
    def versions(self) -> tuple[str, ...]:
        """The rarities that it can have."""
        return (UNIQUE,) if self.unique else RARITIES[:-1]

    @property
    def unique(self) -> bool:
        """Whether it has no rarities."""
        return self.group == UNIQUE


@dataclass(frozen=True)
class Rules:
    """The numbers that hold for every item."""

    slots: int
    odds: Mapping[str, tuple[int, ...]]  # by difficulty, the weight of each of RARITIES
    potential_odds: Mapping[str, int]  # "each" percent of Normal and Magic move up for a level of Potential, "most"
    duplicate: Mapping[str, int]  # Shards for an item that cannot be got
    improve: Mapping[str, int]  # Shards to reach a rarity
    owed_from: int  # so many are offered before an owed item is drawn


@dataclass(frozen=True)
class Listed:
    """The list, and the rules."""

    rules: Rules
    items: tuple[Item, ...]


def _effect(raw: Mapping[str, object], value: int) -> Effect:
    if "by" not in raw:  # of a unique, which names its own numbers
        return effect(dict(raw))
    by = raw["by"]
    share = value / 100
    # "faster" is for a time: so much faster takes one part in that much less of it.
    ways = {"more": 1 + share, "less": 1 - share, "faster": 1 / (1 + share), "share": share, "plus": value}
    number = ways[str(by)]
    return effect({**{key: each for key, each in raw.items() if key != "by"}, "value": number})


@cache
def _pieces() -> Catalogue:
    """Read the civilizations once: every line of every item is looked up in them."""
    return civs()


def line_effects(line: Line, step: int) -> tuple[Effect, ...]:
    found = _pieces()
    # "All costs" names four resources. A share off what nothing there costs can never be seen, so it is not given.
    every = (_effect(each, line.values[step]) for each in line.effects)
    return tuple(each for each in every if not changes_nothing(found, each))


def lines_at(item: Item, rarity: str) -> tuple[tuple[Line, int], ...]:
    """Give the lines of an item of this rarity besides the main one, each with its step."""
    if item.unique:
        return ()
    step = LINES[rarity] - 1
    return tuple((line, step) for line in item.lines[: LINES[rarity]] if line.values[step])


def effects_at(item: Item, rarity: str) -> tuple[Effect, ...]:
    """Give all that an item of this rarity does."""
    main = line_effects(item.main, 0 if item.unique else LINES[rarity])
    return main + tuple(each for line, step in lines_at(item, rarity) for each in line_effects(line, step))


def missing(item: Item) -> str:
    """Say why the script cannot give all that this item does at every rarity, or nothing."""
    found = _pieces()
    for rarity in item.versions:
        if why := why_not(found, effects_at(item, rarity)):
            return why
    return ""


class _Line(TypedDict):
    says: str
    values: list[int]
    effects: list[dict[str, object]]


class _Item(TypedDict):
    id: str
    name: str
    group: str
    type: str
    says: str
    values: list[int]
    effects: list[dict[str, object]]
    lines: list[str]


class _Unique(TypedDict):
    id: str
    name: str
    gives: str
    costs: str
    effects: list[dict[str, object]]


class _File(TypedDict):
    slots: int
    odds: dict[str, list[int]]
    potential_odds: dict[str, int]
    duplicate: dict[str, int]
    improve: dict[str, int]
    owed_from: int
    types: dict[str, dict[str, _Line]]
    items: list[_Item]
    uniques: list[_Unique]


def _line(raw: _Line) -> Line:
    return Line(raw["says"], tuple(raw["values"]), tuple(raw["effects"]))


def _proofs(raw: Mapping[str, Mapping[str, str]]) -> dict[str, Proof]:
    """Read the proofs of one item, by rarity. A proof names more than a `Proof` holds, such as its date."""
    names = tuple(each.name for each in fields(Proof) if each.name != "level")
    return {rarity: Proof(**{key: proof[key] for key in names if key in proof}) for rarity, proof in raw.items()}  # pyright: ignore[reportArgumentType] the fields that are left are all text


@cache
def load(path: Path = FILE, proofs: Path = PROOFS) -> Listed:
    """Read the list of items, and what the bench has proven of them."""
    written = cast(
        "dict[str, dict[str, dict[str, str]]]",
        json.loads(proofs.read_text(encoding="utf-8")) if proofs.is_file() else {},
    )
    raw = cast("_File", json.loads(path.read_text(encoding="utf-8")))
    rules = Rules(
        raw["slots"],
        {key: tuple(value) for key, value in raw["odds"].items()},
        raw["potential_odds"],
        raw["duplicate"],
        raw["improve"],
        raw["owed_from"],
    )
    types = {kind: {key: _line(line) for key, line in lines.items()} for kind, lines in raw["types"].items()}
    found = [
        Item(
            id=each["id"],
            name=each["name"],
            group=each["group"],
            type=each["type"],
            main=Line(each["says"], tuple(each["values"]), tuple(each["effects"])),
            lines=tuple(types[each["type"]][key] for key in each["lines"]),
            proofs=_proofs(written.get(f"{CIV.lower()}/{each['id']}", {})),
        )
        for each in raw["items"]
    ]
    found += [
        Item(
            id=each["id"],
            name=each["name"],
            group=UNIQUE,
            type="",
            main=Line(each["gives"], (1,), tuple(each["effects"])),
            costs=each["costs"],
            proofs=_proofs(written.get(f"{CIV.lower()}/{each['id']}", {})),
        )
        for each in raw["uniques"]
    ]
    return Listed(rules, tuple(found))


def piece(item: Item) -> Piece:
    """Give an item as the bench and the proofs know it: a piece whose versions are its rarities."""
    versions = {rarity: effects_at(item, rarity) for rarity in item.versions}
    return Piece(CIV, item.id, "bonus", versions, proofs=item.proofs)


def with_items(found: Catalogue, listed: Listed) -> Catalogue:
    """Add the items that the script gives to the pieces of the civilizations."""
    pieces = (piece(each) for each in listed.items if not missing(each))
    return replace(found, pieces={**found.pieces, **{each.key: each for each in pieces}})


def offered(listed: Listed, repository: Path) -> tuple[Item, ...]:
    """Give the items that a player can get: each rarity is given by the script, and a match has shown it."""
    found = _pieces()

    def seen(item: Item) -> bool:
        if missing(item):
            return False
        made = piece(item)
        return not any(proof_fault(found, made, rarity, repository) for rarity in item.versions)

    return tuple(item for item in listed.items if seen(item))


def rank(rarity: str) -> int:
    """Order the rarities. Not found comes before all."""
    return RARITIES.index(rarity) if rarity else -1


def _odds(rules: Rules, difficulty: str, potential: int) -> list[float]:
    weights: list[float] = list(map(float, rules.odds[difficulty]))
    part = min(rules.potential_odds["most"], potential * rules.potential_odds["each"]) / 100
    moved, rest = sum(weights[:2]) * part, sum(weights[2:])
    if not rest:
        return weights
    return [each * (1 - part) for each in weights[:2]] + [each + moved * each / rest for each in weights[2:]]


@dataclass(frozen=True)
class Drawn:
    """What a draw of an item brings: the item in a rarity, or so many Shards where it cannot be had."""

    item: str = ""
    rarity: str = ""
    shards: int = 0


def can_improve(item: Item, owned: Mapping[str, str]) -> bool:
    """Say whether a draw can still bring something of this item."""
    return rank(owned.get(item.id, "")) < rank(item.versions[-1])


def draw(  # noqa: PLR0913 what a draw follows from, each named
    catalogue: Listed,
    offered_items: tuple[Item, ...],
    owned: Mapping[str, str],
    *,
    seed: int,
    difficulty: str,
    potential: int,
    certain: bool = False,
) -> Drawn:
    """Say which item a draw gives. One that is owned as good already, or none to offer, pays Shards instead.

    A `certain` draw is one that the player was promised: it picks among the items that can still get better, and
    gives at least the next rarity. Shards only when there is none left.
    """
    rng = random.Random(f"{seed}:item")
    rarity = rng.choices(RARITIES, _odds(catalogue.rules, difficulty, potential))[0]
    open_items = [each for each in offered_items if not certain or can_improve(each, owned)]
    choice = [each for each in open_items if each.unique == (rarity == UNIQUE)]
    if not choice and rarity == UNIQUE:
        rarity, choice = RARITIES[-2], [each for each in open_items if not each.unique]
    if certain and open_items:
        found = rng.choice(choice or open_items)
        if found.unique:
            return Drawn(found.id, UNIQUE)
        least = rank(owned.get(found.id, "")) + 1
        return Drawn(found.id, RARITIES[max(least, min(rank(rarity), rank(RARITIES[-2])))])
    if choice:
        found = rng.choice(choice)
        if rank(owned.get(found.id, "")) < rank(rarity):
            return Drawn(found.id, rarity)
    return Drawn(shards=catalogue.rules.duplicate[rarity])


def next_rarity(item: Item, rarity: str) -> str:
    """Give the rarity that improving reaches, or nothing."""
    return "" if item.unique or not rarity or rarity == RARITIES[-2] else RARITIES[rank(rarity) + 1]


def wear(catalogue: Listed, worn: tuple[str, ...], name: str) -> tuple[str, ...]:
    """Put an item on. With every slot taken, the one that was put on first leaves."""
    kept = tuple(each for each in worn if each != name)
    return (*kept, name)[-catalogue.rules.slots :]


def paid(purse: Mapping[str, int], price: int) -> dict[str, int] | None:
    """Take Shards of any civilization from the purse, from the largest piles first. None when there are too few."""
    piles = sorted((key for key in purse if key.startswith("shards:")), key=lambda key: (-purse[key], key))
    if sum(purse[key] for key in piles) < price:
        return None
    left = dict(purse)
    for key in piles:
        taken = min(price, left[key])
        left[key] -= taken
        price -= taken
    return left


def by_name(catalogue: Listed) -> dict[str, Item]:
    """Give the items by their id."""
    return {each.id: each for each in catalogue.items}


def in_battle(
    catalogue: Listed, offered_items: tuple[Item, ...], owned: Mapping[str, str], worn: tuple[str, ...]
) -> tuple[tuple[str, str], ...]:
    """Give the items that go into a battle, each with its rarity: the worn ones that can still be given."""
    known = {each.id for each in offered_items}
    return tuple((name, owned[name]) for name in worn[: catalogue.rules.slots] if name in owned and name in known)


def effects_of(catalogue: Listed, taken: tuple[tuple[str, str], ...]) -> tuple[Effect, ...]:
    """Give what these items do together."""
    found = by_name(catalogue)
    return tuple(each for name, rarity in taken for each in effects_at(found[name], rarity))


def all_of(catalogue: Listed) -> tuple[Item, ...]:
    """Give the whole list, for looking at the screens with made-up data."""
    return catalogue.items
