"""A castle match: tries units that have an Elite form. Each player trains and researches what he can.

The script orders the training and the research at the Castle as a player would, so nobody has to click. What the
players of one match are:

- control: the civilization of the unit, with nothing. It shows that the orders work, and what the Elite form changes.
- taken: the same civilization, with the unit taken away.
- borrowed: another civilization, given one unit with the research of its Elite form, as a player of a battle has
  one. With `elite.WAY` set to the other way it is "by itself", without the research.
- nothing: another civilization with nothing. It must not be able to train the unit, else the match proves nothing.
"""

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import NotRequired, TypedDict, cast

from crucible.bench.plan import Subject
from crucible.civs.load import Catalogue
from crucible.civs.model import Piece
from crucible.civs.offer import digest
from crucible.give import elite
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import REMOVED, effects_of

CONTROL, TAKEN, BORROWED, BY_ITSELF, NOTHING = "control", "taken", "borrowed", "by itself", "nothing"
KIND = "castle"
# The usual one (the Longbowman, whose taking away a new save needs), one of the large group that only a Castle trains,
# one of two kinds, and one with a second building.
DEFAULT = (("britons/longbowman", "franks/throwing_axeman"), ("bengalis/ratha", "bulgarians/konnik"))
HELD = ("goths/huskarl", "huns/tarkan")  # the units of `elite.HELD`
PER_MATCH = 2
PLAIN_PER_MATCH = 6  # units without an Elite form: one borrower each, and the player with nothing
_WATER = 45  # The Dock. A match stands on grass alone.
_UPGRADE = 3  # The number of this effect in the game's data.
_BORROWERS = ("BRITONS", "FRANKS", "GOTHS")  # The first that owns none of the units of the match.
_PARSER_NAMES = {"INCA": "INCAS", "MAYA": "MAYANS"}


@dataclass(frozen=True)
class Unit:
    """One unit of a match, by the numbers of the game."""

    key: str
    base: int
    form: int  # The Elite form.
    research: int
    at: int
    age: int = 0  # Of a unit without an Elite form: before this age nobody may be able to train it.


@dataclass(frozen=True)
class Holder:
    """One player of the match."""

    player: int
    role: str
    civilization: str
    units: tuple[str, ...]  # Keys of the pieces that are read for him.


@dataclass(frozen=True)
class CastlePlan:
    """One castle match. `subjects` are the versions that its proofs are about."""

    name: str
    mark: int
    units: tuple[Unit, ...]
    holders: tuple[Holder, ...]
    subjects: tuple[Subject, ...]
    kind: str = KIND

    @property
    def arrival(self) -> bool:
        """Say whether this is a look into a real battle, which has no control and proves no piece."""
        return all(each.role not in (CONTROL, NOTHING) for each in self.holders)

    def unit(self, key: str) -> Unit:
        """Find a unit of the match."""
        return next(each for each in self.units if each.key == key)


def civilization(piece: Piece) -> str:
    """Give the parser's name of the civilization of a piece."""
    return _PARSER_NAMES.get(piece.civ.upper(), piece.civ.upper())


def unit_of(catalogue: Catalogue, key: str, *, held: bool = False) -> Unit:
    """Give the numbers of a unit piece.

    Raises:
        UndeliverableError: a castle match cannot try it.
    """
    piece = catalogue.piece(key)
    trained = [each for each in piece.versions["normal"] if each.do == "train"]
    found = catalogue.elite_of(trained[0].on) if trained else None
    if trained and not found and (where := catalogue.trained_of(trained[0].on)):
        if where.at == _WATER:
            raise UndeliverableError(f"{key} is a ship, and a match has no water")
        base = where.places[0][0]
        return Unit(key, base, base, 0, where.at, where.age)  # no Elite form, and so no research
    if piece.slot != "unit" or not found or not found.units:
        raise UndeliverableError(f"{key} is not a unit that a castle match can try")
    if found.at != elite.CASTLE:
        raise UndeliverableError(f"{key} is not trained at the Castle, where alone a free button is known")
    base = found.units[0]
    if base in elite.HELD and not held:
        raise UndeliverableError(f"{key} is not given: the game was not seen to train it, `castle --held` tries it")
    form = next(second for kind, first, second, *_ in found.does if first == base and kind == _UPGRADE)
    return Unit(key, base, form, found.research, found.at)


def subject(catalogue: Catalogue, player: int, key: str, version: str, way: str = "") -> Subject:
    """Give what a proof of this version would hold, if it is given this way."""
    effects = effects_of(catalogue.piece(key), version)
    now = sent(catalogue, effects, way)
    return Subject(player, key, version, digest(effects), delivered=now.delivered, targets=now.targets)


def way_of(role: str) -> str:
    """Give the way of the Elite form that a player of this role is given."""
    if role in elite.TRIED:
        return role
    return elite.BY_ITSELF if role == BY_ITSELF else elite.RESEARCH


def plan(catalogue: Catalogue, keys: Sequence[str], name: str, mark: int) -> CastlePlan:
    """Give the plan of a match for up to two units with an Elite form, or up to six without.

    Raises:
        UndeliverableError: a castle match cannot try one of them.
    """
    units = tuple(unit_of(catalogue, key) for key in keys)
    owners = [civilization(catalogue.piece(key)) for key in keys]
    borrower = next(each for each in _BORROWERS if each not in owners)
    plain = [not unit.research for unit in units]
    if any(plain) != all(plain):
        raise UndeliverableError("units with and without an Elite form are tried in matches of their own")
    seats: list[tuple[str, str, tuple[str, ...]]] = []
    # Without an Elite form there is nothing to compare with: the player with nothing alone shows what counts.
    for key, owner in zip(keys, owners, strict=True):
        if not all(plain):
            seats += [(CONTROL, owner, (key,)), (TAKEN, owner, (key,))]
    role = BY_ITSELF if elite.WAY == elite.BY_ITSELF else BORROWED  # as a battle gives it
    seats += [(role, borrower, (key,)) for key in keys]
    seats += [(NOTHING, borrower, tuple(keys))]
    holders = tuple(Holder(number, *seat) for number, seat in enumerate(seats, start=2))
    subjects: list[Subject] = []
    for each in holders:
        if each.role == TAKEN:
            subjects += [subject(catalogue, each.player, key, REMOVED) for key in each.units]
        if each.role in (BORROWED, BY_ITSELF):
            way = way_of(each.role)
            subjects += [subject(catalogue, each.player, key, "normal", way) for key in each.units]
    return CastlePlan(name, mark, units, holders, tuple(subjects))


def held_plan(catalogue: Catalogue, name: str, mark: int) -> CastlePlan:
    """Give the match for the units that are not given: each way tried for each, beside their own civilizations."""
    units = tuple(unit_of(catalogue, key, held=True) for key in HELD)
    seats = [(CONTROL, civilization(catalogue.piece(key)), (key,)) for key in HELD]
    seats += [(way, _BORROWERS[0], (key,)) for way in elite.TRIED for key in HELD]
    seats += [(NOTHING, _BORROWERS[0], HELD)]
    holders = tuple(Holder(number, *seat) for number, seat in enumerate(seats, start=2))
    subjects = tuple(
        subject(catalogue, each.player, key, "normal", each.role)
        for each in holders
        if each.role in elite.TRIED
        for key in each.units
    )
    return CastlePlan(name, mark, units, holders, subjects)


class Stored(TypedDict):
    """A castle plan as it stands in a file."""

    name: str
    mark: int
    units: list[dict[str, object]]
    holders: list[dict[str, object]]
    subjects: list[dict[str, object]]
    kind: NotRequired[str]


def as_stored(found: CastlePlan) -> dict[str, object]:
    """Give a plan as a file holds it. A unit and a subject name their `piece`, as in the other plans."""
    whole: dict[str, object] = dict(asdict(found))
    for part in ("units", "subjects"):
        listed = cast("Sequence[dict[str, object]]", whole[part])
        whole[part] = [{"piece" if name == "key" else name: value for name, value in s.items()} for s in listed]
    return whole


def from_stored(raw: Stored) -> CastlePlan:
    """Turn what a file holds into a plan."""

    def named(listed: list[dict[str, object]]) -> list[dict[str, object]]:
        return [{"key" if name == "piece" else name: value for name, value in s.items()} for s in listed]

    units = tuple(Unit(**each) for each in named(raw["units"]))  # pyright: ignore[reportArgumentType] written by `stored`
    holders = tuple(
        Holder(cast("int", h["player"]), str(h["role"]), str(h["civilization"]), tuple(cast("list[str]", h["units"])))
        for h in raw["holders"]
    )
    subjects = tuple(Subject(**each) for each in named(raw["subjects"]))  # pyright: ignore[reportArgumentType] written by `stored`
    return CastlePlan(raw["name"], raw["mark"], units, holders, subjects)


def stored(found: CastlePlan) -> str:
    """Write a plan as text, on one line."""
    return json.dumps(as_stored(found), separators=(",", ":")) + "\n"
