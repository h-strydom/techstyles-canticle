"""Reads the tree out of an installed game: `empires2_x2_p1.dat` with genieutils-py, and the English names.

Works for AoE2 DE and for Return of Rome, which stands in the same installation as a mode with its own data.
"""

import hashlib
import json
import re
import struct
import zlib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, TypedDict, cast

from genieutils.datfile import DatFile  # pyright: ignore[reportMissingTypeStubs] it has none

from techtree.tree import (
    BUILDING,
    UNIT,
    Age,
    Change,
    Command,
    Cost,
    People,
    Place,
    Technology,
    Thing,
    Tree,
    UnreadableError,
)

DATA = Path("resources", "_common", "dat")
TEXTS = Path("resources", "en", "strings", "key-value")
NOTHING = -1
IS_BUILDING = 80  # The type of a unit that is a building.
# Classes that count with the units although the game makes them like buildings: walls, gates, towers, and a trebuchet
# that is packed or stands.
NOT_BUILDINGS = (27, 39, 52, 51, 54)
BUILD = 101  # A task of a unit.
ENABLE, UPGRADE, SPAWN = 2, 3, 7


@dataclass(frozen=True)
class Game:
    """What the data file does not say about itself."""

    folder: Path
    texts: tuple[Path, ...]
    ages: tuple[tuple[int, int], ...]  # The technology of each age, and the one for a start in it.


GAMES = {
    "aoe2-de": Game(
        Path(),
        (TEXTS / "key-value-strings-utf8.txt", TEXTS / "key-value-paphos-strings-utf8.txt"),
        ((104, NOTHING), (101, 298), (102, 309), (103, 311)),
    ),
    "return-of-rome": Game(
        Path("modes", "Pompeii"),
        (
            TEXTS / "key-value-strings-utf8.txt",
            Path("modes", "Pompeii") / TEXTS / "key-value-pompeii-strings-utf8.txt",
        ),
        ((100, NOTHING), (101, NOTHING), (102, NOTHING), (103, NOTHING)),
    ),
}
CENTER, FOUNDATION, BUILDER, VILLAGERS = 109, 621, 118, (83, 293)  # The same in both games.


class _Amount(Protocol):
    type: int
    amount: int
    flag: int


class _Command(Protocol):
    type: int
    a: int
    b: int
    c: int
    d: float


class _Effect(Protocol):
    effect_commands: Sequence[_Command]


class _Study(Protocol):
    location_id: int
    research_time: int


class _Technology(Protocol):
    name: str
    civ: int
    full_tech_mode: int
    language_dll_name: int
    effect_id: int
    required_techs: Sequence[int]
    required_tech_count: int
    resource_costs: Sequence[_Amount]
    research_locations: Sequence[_Study]


class _Training(Protocol):
    unit_id: int
    train_time: int
    button_id: int


class _Creatable(Protocol):
    train_locations: Sequence[_Training]
    resource_costs: Sequence[_Amount]


class _Annex(Protocol):
    unit_id: int


class _Building(Protocol):
    tech_id: int
    stack_unit_id: int
    transform_unit: int
    annexes: Sequence[_Annex]


class _Task(Protocol):
    action_type: int
    unit_id: int


class _Bird(Protocol):
    tasks: Sequence[_Task]


class Unit(Protocol):
    """What we read of a unit."""

    name: str
    type: int
    class_: int
    language_dll_name: int
    enabled: int
    creatable: _Creatable | None
    building: _Building | None
    bird: _Bird | None


class _Civilization(Protocol):
    name: str
    tech_tree_id: int
    team_bonus_id: int
    units: Sequence[Unit | None]


class Data(Protocol):
    """What we read of the game's data."""

    techs: Sequence[_Technology]
    effects: Sequence[_Effect]
    civs: Sequence[_Civilization]


class _Named(TypedDict):
    internal_name: str
    data_name: str
    name_string_id: int


class _Civilizations(TypedDict):
    civilization_list: list[_Named]


def read_texts(paths: Iterable[Path]) -> dict[int, str]:
    """Read the game's texts that have a number. A later file replaces what an earlier one says."""
    found: dict[int, str] = {}
    for path in paths:
        text = path.read_text(encoding="utf-8-sig")
        found.update({int(line[1]): line[2] for line in re.finditer(r'^(\d+)\s+"([^"]*)"', text, re.MULTILINE)})
    return found


def _cost(amounts: Iterable[_Amount]) -> Cost:
    """Give what is paid. Room for people is not paid, and has the flag 0."""
    return {each.type: each.amount for each in amounts if each.type >= 0 and each.flag and each.amount}


def _group(unit: Unit) -> str:
    return BUILDING if unit.type == IS_BUILDING and unit.class_ not in NOT_BUILDINGS else UNIT


def _places(unit: Unit) -> tuple[Place, ...]:
    """Give all places, also the empty ones: a bonus can fill them."""
    return tuple(Place(e.unit_id, e.train_time) for e in unit.creatable.train_locations) if unit.creatable else ()


def _becomes(number: int, unit: Unit) -> tuple[int, ...]:
    if unit.building is None:
        return ()
    others = (unit.building.stack_unit_id, unit.building.transform_unit, *(e.unit_id for e in unit.building.annexes))
    return tuple(dict.fromkeys(each for each in others if each not in (NOTHING, 0, number)))


def _thing(number: int, unit: Unit, texts: dict[int, str]) -> Thing:
    tasks = unit.bird.tasks if unit.bird else ()
    return Thing(
        name=texts.get(unit.language_dll_name, ""),
        group=_group(unit),
        kind=unit.class_,
        places=_places(unit),
        cost=_cost(unit.creatable.resource_costs) if unit.creatable else {},
        on=bool(unit.enabled),
        starts=unit.building.tech_id if unit.building else NOTHING,
        becomes=_becomes(number, unit),
        builds=tuple(sorted({each.unit_id for each in tasks if each.action_type == BUILD and each.unit_id >= 0})),
        inside=unit.name,
        button=not unit.creatable or any(each.button_id for each in unit.creatable.train_locations),
    )


def _commands(data: Data, number: int) -> tuple[Command, ...]:
    if number < 0:
        return ()
    return tuple(Command(e.type, e.a, e.b, e.c, round(e.d, 4)) for e in data.effects[number].effect_commands)


def _technology(data: Data, raw: _Technology, texts: dict[int, str]) -> Technology:
    places = tuple(Place(e.location_id, e.research_time) for e in raw.research_locations if e.location_id >= 0)
    return Technology(
        name=texts.get(raw.language_dll_name, raw.name) if places else "",
        needs=tuple(each for each in raw.required_techs if each >= 0),
        enough=raw.required_tech_count,
        places=places,
        cost=_cost(raw.resource_costs),
        people=raw.civ,
        mode=raw.full_tech_mode,
        does=_commands(data, raw.effect_id),
        inside=raw.name,
    )


def _wanted(things: dict[int, Thing], technologies: dict[int, Technology]) -> set[int]:
    """Leave out what nobody can come to have, such as arrows, trees and heroes that only an editor places."""
    named = {
        each
        for technology in technologies.values()
        for command in technology.does
        for each in {ENABLE: (command.a,), UPGRADE: (command.a, command.b), SPAWN: (command.a, command.b)}.get(
            command.kind, ()
        )
    }
    wanted = named | {CENTER, FOUNDATION, BUILDER, *VILLAGERS}
    wanted |= {n for n, thing in things.items() if thing.starts >= 0 or any(p.thing >= 0 for p in thing.places)}
    fresh = wanted
    while fresh:
        fresh = {other for n in fresh if n in things for other in things[n].becomes} - wanted
        wanted |= fresh
    return wanted & set(things)


def tree_of(data: Data, game: str, names: Sequence[tuple[str, str]], texts: dict[int, str], source: str = "") -> Tree:
    """Turn the data into a tree.

    `names` are those of the civilizations in the order of the data: for players, and for scenario files.
    """
    first = data.civs[1]
    every = {number: _thing(number, unit, texts) for number, unit in enumerate(first.units) if unit}
    # An unused technology belongs to nobody, or needs itself.
    technologies = {number: _technology(data, raw, texts) for number, raw in enumerate(data.techs) if raw.civ != 0}
    wanted = _wanted(every, technologies)
    things = {number: thing for number, thing in every.items() if number in wanted}
    peoples: dict[str, People] = {}
    for number, civilization in enumerate(data.civs[1:], start=1):
        changes: dict[int, Change] = {}
        for each, thing in things.items():
            unit = civilization.units[each]
            change = Change(bool(unit.enabled), _places(unit)) if unit else Change(on=False, places=())
            if change != (thing.on, thing.places):
                changes[each] = change
        tree, team = _commands(data, civilization.tech_tree_id), _commands(data, civilization.team_bonus_id)
        name, inside = names[number]
        peoples[name] = People(number, tree, team, changes, inside)
    ages = tuple(
        Age(texts.get(data.techs[technology].language_dll_name, data.techs[technology].name), technology, started)
        for technology, started in GAMES[game].ages
    )
    return Tree(game, source, ages, CENTER, FOUNDATION, BUILDER, VILLAGERS, things, technologies, peoples)


def read(installation: Path, game: str) -> Tree:
    """Read the tree of one game from an installation. It takes half a minute, and changes nothing there.

    Raises:
        UnreadableError: a file is missing, or the library cannot read it.
    """
    folder = installation / GAMES[game].folder / DATA
    path = folder / "empires2_x2_p1.dat"
    try:
        texts = read_texts(installation / each for each in GAMES[game].texts)
        listed = cast("_Civilizations", json.loads((folder / "civilizations.json").read_text(encoding="utf-8-sig")))
        source = hashlib.sha256(path.read_bytes()).hexdigest()
        raw: object = DatFile.parse(str(path))  # pyright: ignore[reportUnknownMemberType] an untyped option
    except (OSError, ValueError, AssertionError, EOFError, zlib.error, struct.error) as problem:
        raise UnreadableError(
            f"Cannot read {game} in {installation} ({type(problem).__name__}: {problem})."
        ) from problem
    names = [
        (texts.get(each["name_string_id"], each["internal_name"]), each["data_name"])
        for each in listed["civilization_list"]
    ]
    return tree_of(cast("Data", cast("object", raw)), game, names, texts, source)
