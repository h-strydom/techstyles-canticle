"""Reads the pieces from the data files beside this module."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.civs.model import AGES, SLOTS, VERSIONS, AllySeen, Borrowed, Effect, Elite, Group, Piece, Proof, Trained

DATA = Path(__file__).parent / "data"
CLASS = "class:"


class BadDataError(Exception):
    """A data file says something that has no meaning."""


@dataclass(frozen=True)
class Catalogue:
    """All pieces, and the names they use."""

    pieces: dict[str, Piece]
    groups: dict[str, Group]
    things: dict[str, tuple[int, ...]]
    technologies: dict[str, tuple[int, ...]]
    rare: Mapping[str, tuple[str, ...]] = field(default_factory=dict[str, tuple[str, ...]])  # Who has what few have.
    game: str = ""  # The version of the game that a proof has to come from. Raised by hand in `game.json`.

    costs: Mapping[str, Mapping[str, list[str]]] = field(default_factory=dict[str, "Mapping[str, list[str]]"])

    # What the things cost that a fixed discount names, by resource: `data/prices.json`.
    prices: Mapping[str, Mapping[str, int]] = field(default_factory=dict[str, "Mapping[str, int]"])

    # What everything costs, by kind, resource and number: `data/bases.json`.
    bases: Mapping[str, Mapping[str, Mapping[int, int]]] = field(
        default_factory=dict[str, "Mapping[str, Mapping[int, int]]"]
    )

    # Numbers of units without a class, by "attribute:class". The game reads -1 for those, and also for a real -1.
    lacks: Mapping[str, list[int]] = field(default_factory=dict[str, list[int]])
    lacks_game: str = ""  # The version of the game whose data `lacks` comes from.

    elites: Mapping[str, Elite] = field(default_factory=dict[str, Elite])  # By the first unit that the piece names.
    elites_game: str = ""  # The version of the game whose data `elites` comes from.
    trained: Mapping[str, Trained] = field(default_factory=dict[str, Trained])  # By the first unit the piece names.
    trained_game: str = ""  # The version of the game whose data `trained` comes from.

    # What a version did when a match used it as a trap, by "key:version", so that the match can still be judged.
    retired: Mapping[str, tuple[Effect, ...]] = field(default_factory=dict[str, tuple[Effect, ...]])
    then: bool = False  # Set where an earlier match is judged, for which a trap is given as it was then.

    borrowed: Mapping[str, Borrowed] = field(default_factory=dict[str, Borrowed])  # By the `stat` of `as_game`.

    allies: Mapping[str, AllySeen] = field(default_factory=dict[str, AllySeen])  # By "key:version".

    def trained_of(self, units: tuple[str, ...]) -> Trained | None:
        """Find where the units that an effect names are trained, if they have no Elite form."""
        return next((self.trained[name] for name in units if name in self.trained), None)

    def elite_of(self, units: tuple[str, ...]) -> Elite | None:
        """Find the Elite form of the units that an effect names, if the game has one."""
        return next((self.elites[name] for name in units if name in self.elites), None)

    def piece(self, key: str) -> Piece:
        """Find a piece such as "britons/shepherds".

        Raises:
            BadDataError: there is no such piece.
        """
        if key not in self.pieces:
            raise BadDataError(f"There is no piece {key}.")
        return self.pieces[key]


class _Piece(TypedDict):
    id: str
    slot: str
    versions: dict[str, list[dict[str, object]]]
    needs: NotRequired[str]
    technology: NotRequired[str]
    age: NotRequired[str]
    proofs: NotRequired[dict[str, dict[str, str]]]


class _Civ(TypedDict):
    civ: str
    proposed: NotRequired[bool]
    pieces: list[_Piece]


class _Group(TypedDict):
    name: str | list[str]  # A list where one name would leave open what is in the group.
    things: NotRequired[list[str]]
    technologies: NotRequired[list[str]]
    every: NotRequired[str]


_LISTS = ("on", "but", "by", "at", "technologies", "but_technologies", "resources")
_RENAMED = {"class": "damage_class", "from": "source"}


def effect(raw: Mapping[str, object]) -> Effect:
    """Turn one effect of a data file into the model.

    Raises:
        BadDataError: a field is unknown, or an age is none.
    """
    fields: dict[str, object] = {}
    for key, value in raw.items():
        name = _RENAMED.get(key, key)
        fields[name] = tuple(cast("list[str]", value)) if name in (*_LISTS, "source") else value
    if fields.get("from_age", "") not in ("", *AGES):
        raise BadDataError(f"No age {fields['from_age']}.")
    try:
        return Effect(**fields)  # pyright: ignore[reportArgumentType] the names are checked by the call
    except TypeError as problem:
        raise BadDataError(f"{raw} is no effect: {problem}") from problem


def _proof(civ: str, raw: dict[str, str]) -> Proof:
    proof = Proof(
        raw.get("results", ""),
        raw.get("match", ""),
        raw.get("effects", ""),
        delivered=raw.get("delivered", ""),
        targets=raw.get("targets", ""),
        game=raw.get("game", ""),
    )
    if not (proof.results and proof.match and proof.effects):
        raise BadDataError(f"{civ}: a proof names a result file, a match in it and the effects it showed.")
    return proof


def _bench_proofs(folder: Path) -> dict[str, dict[str, dict[str, str]]]:
    """Read what the test bench wrote, apart from the pieces themselves."""
    found: dict[str, dict[str, dict[str, str]]] = {}
    for path in sorted((folder / "proofs").glob("*.json")):
        found |= cast("dict[str, dict[str, dict[str, str]]]", _read(path))
    return found


def _piece(civ: str, raw: _Piece, *, proposed: bool) -> Piece:
    if raw["slot"] not in SLOTS or not set(raw["versions"]) <= set(VERSIONS) or "normal" not in raw["versions"]:
        raise BadDataError(f"{civ} {raw['id']}: a slot or version that we do not have.")
    return Piece(
        civ=civ,
        proposed=proposed,
        needs=raw.get("needs", ""),
        id=raw["id"],
        slot=raw["slot"],
        versions={name: tuple(effect(each) for each in effects) for name, effects in raw["versions"].items()},
        technology=raw.get("technology", ""),
        age=raw.get("age", ""),
        proofs={name: _proof(civ, each) for name, each in raw.get("proofs", {}).items()},
    )


def _read(path: Path) -> object:
    return cast("object", json.loads(path.read_text(encoding="utf-8")))


def _numbers(path: Path) -> dict[str, tuple[int, ...]]:
    return {name: tuple(each) for name, each in cast("dict[str, list[int]]", _read(path)).items()}


def _game(folder: Path) -> str:
    path = folder / "game.json"
    return cast("dict[str, str]", _read(path))["version"] if path.exists() else ""


def _costs(folder: Path) -> dict[str, dict[str, list[str]]]:
    path = folder / "costs.json"
    return cast("dict[str, dict[str, list[str]]]", _read(path)) if path.exists() else {}


def _bases(folder: Path) -> dict[str, dict[str, dict[int, int]]]:
    path = folder / "bases.json"
    read = cast("dict[str, dict[str, dict[str, int]]]", _read(path)) if path.exists() else {}
    return {
        kind: {resource: {int(n): price for n, price in found.items()} for resource, found in of.items()}
        for kind, of in read.items()
    }


def _prices(folder: Path) -> dict[str, dict[str, int]]:
    path = folder / "prices.json"
    return cast("dict[str, dict[str, int]]", _read(path)) if path.exists() else {}


class _Lacks(TypedDict):
    version: str
    units: dict[str, list[int]]


def _lacks(folder: Path) -> _Lacks:
    path = folder / "lacks.json"
    return cast("_Lacks", _read(path)) if path.exists() else {"version": "", "units": {}}


class _Elite(TypedDict):
    research: int
    made_by: list[int]
    units: list[int]
    at: int
    places: list[tuple[int, int]]
    does: list[tuple[int, int, int, int, float]]


class _Elites(TypedDict):
    version: str
    units: dict[str, _Elite]


def _elites(folder: Path) -> tuple[str, dict[str, Elite]]:
    path = folder / "elites.json"
    if not path.exists():
        return "", {}
    found = cast("_Elites", _read(path))
    return found["version"], {
        name: Elite(
            each["research"],
            tuple(each["made_by"]),
            tuple(each["units"]),
            each["at"],
            tuple((unit, place) for unit, place in each["places"]),
            tuple((kind, a, b, c, d) for kind, a, b, c, d in each["does"]),
        )
        for name, each in found["units"].items()
    }


class _Trained(TypedDict):
    at: int
    age: int
    places: list[tuple[int, int]]


class _AllTrained(TypedDict):
    version: str
    units: dict[str, _Trained]


def _trained(folder: Path) -> tuple[str, dict[str, Trained]]:
    path = folder / "trained.json"
    if not path.exists():
        return "", {}
    found = cast("_AllTrained", _read(path))
    return found["version"], {
        name: Trained(each["at"], tuple((unit, place) for unit, place in each["places"]), each["age"])
        for name, each in found["units"].items()
    }


def _retired(folder: Path) -> dict[str, tuple[Effect, ...]]:
    path = folder / "retired_traps.json"
    found = cast("dict[str, list[dict[str, object]]]", _read(path)) if path.exists() else {}
    return {name: tuple(effect(each) for each in effects) for name, effects in found.items()}


def ally_records(folder: Path) -> dict[str, AllySeen]:
    """Read what persons saw an ally get. No reading of the bench writes it."""
    path = folder / "allies.json"
    found = cast("dict[str, dict[str, str]]", _read(path)) if path.exists() else {}
    return {
        name: AllySeen(each["match"], each["saw"], each["given"], each["game"], each["date"])
        for name, each in found.items()
    }


class _Borrowed(TypedDict):
    says: list[tuple[str, str, str]]
    commands: list[tuple[int, str, int, str, float]]
    expects: NotRequired[list[tuple[int, str, int, str, float]]]


def _borrowed(folder: Path) -> dict[str, Borrowed]:
    path = folder / "borrowed.json"
    if not path.exists():
        return {}
    found = cast("dict[str, dict[str, _Borrowed]]", _read(path))["effects"]
    return {
        name: Borrowed(
            tuple((change, what, who) for change, what, who in each["says"]),
            tuple((age, how, target, what, value) for age, how, target, what, value in each["commands"]),
            tuple((age, how, target, what, value) for age, how, target, what, value in each.get("expects", [])),
        )
        for name, each in found.items()
    }


def unknown_targets(catalogue: Catalogue) -> list[str]:
    """List the targets of effects and groups that no table knows."""
    found: list[str] = []
    for group in catalogue.groups.values():
        found += [name for name in group.things if name not in catalogue.things]
        found += [name for name in group.technologies if name not in catalogue.technologies]
    for piece in catalogue.pieces.values():
        for each in (e for effects in piece.versions.values() for e in effects):
            for name in (*each.on, *each.but, *each.by, *each.source, *each.at):
                found += [] if _known(name, catalogue.groups, catalogue.things) else [name]
            for name in (*each.technologies, *each.but_technologies):
                found += [] if _known(name, catalogue.groups, catalogue.technologies) else [name]
    return found


def _known(name: str, groups: dict[str, Group], table: dict[str, tuple[int, ...]]) -> bool:
    if name.startswith("@"):
        return name[1:] in groups
    return name.startswith(CLASS) or name in table


def load(folder: Path = DATA) -> Catalogue:
    """Read every civilization and the tables of names.

    Raises:
        BadDataError: a piece stands twice, or an effect has no meaning.
    """
    pieces: dict[str, Piece] = {}
    proven = _bench_proofs(folder)
    for path in sorted((folder / "civs").glob("*.json")):
        civ = cast("_Civ", _read(path))
        for raw in civ["pieces"]:
            if by_bench := proven.get(f"{civ['civ'].lower()}/{raw['id']}"):
                raw["proofs"] = raw.get("proofs", {}) | by_bench
            piece = _piece(civ["civ"], raw, proposed=civ.get("proposed", False))
            if piece.key in pieces:
                raise BadDataError(f"{piece.key} stands twice.")
            pieces[piece.key] = piece
    groups = {
        key: Group(
            names=tuple([raw["name"]] if isinstance(raw["name"], str) else raw["name"]),
            things=tuple(raw.get("things", [])),
            technologies=tuple(raw.get("technologies", [])),
            every=raw.get("every", ""),
        )
        for key, raw in cast("dict[str, _Group]", _read(folder / "groups.json")).items()
    }
    lacks = _lacks(folder)
    elites_game, elites = _elites(folder)
    trained_game, trained = _trained(folder)
    return Catalogue(
        pieces=pieces,
        groups=groups,
        game=_game(folder),
        costs=_costs(folder),
        prices=_prices(folder),
        bases=_bases(folder),
        lacks=lacks["units"],
        lacks_game=lacks["version"],
        elites=elites,
        elites_game=elites_game,
        retired=_retired(folder),
        borrowed=_borrowed(folder),
        allies=ally_records(folder),
        trained=trained,
        trained_game=trained_game,
        things=_numbers(folder / "things.json"),
        technologies=_numbers(folder / "technologies.json"),
        rare={name: tuple(civs) for name, civs in cast("dict[str, list[str]]", _read(folder / "rare.json")).items()},
    )


@cache
def shipped() -> Catalogue:
    """Give the catalogue that comes with the program, read once. What asks for every command asks here."""
    return load()
