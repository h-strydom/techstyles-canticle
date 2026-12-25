"""Reads the technology tree of Return of Rome from the game's data into tree.json, for the walk in `limits`.

It has to run again after an update of the game that changes the tree (decision 0016).
"""

import json
import struct
import zlib
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol, cast

from genieutils.datfile import DatFile  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.cursor import UnreadableError

SWITCH_ON = 2  # A command of a technology: bring a thing in, or take it away.
UPGRADE = 3  # A command of a technology: a thing becomes another one.
NOTHING = -1
KEPT_WITHOUT_A_MAKER = (109, 118)  # The Town Center that stands from the start, and what builds.


class Command(Protocol):
    """One effect of a technology. What a, b and c mean depends on the type."""

    type: int
    a: int
    b: int


class Place(Protocol):
    """Where something is trained."""

    unit_id: int


class Study(Protocol):
    """Where something is researched."""

    location_id: int


class _Effect(Protocol):
    effect_commands: Sequence[Command]


class _Technology(Protocol):
    name: str
    civ: int
    effect_id: int
    required_techs: Sequence[int]
    required_tech_count: int
    research_locations: Sequence[Study]


class _Creatable(Protocol):
    train_locations: Sequence[Place]


class _Building(Protocol):
    tech_id: int


class _Unit(Protocol):
    name: str
    enabled: int
    creatable: _Creatable | None
    building: _Building | None


class _Civilization(Protocol):
    units: Sequence[_Unit | None]


class Data(Protocol):
    """What we read of the game's data."""

    techs: Sequence[_Technology]
    effects: Sequence[_Effect]
    civs: Sequence[_Civilization]


type _Row = dict[str, object]


def _makers(unit: _Unit) -> set[int]:
    places = unit.creatable.train_locations if unit.creatable else ()
    return {place.unit_id for place in places if place.unit_id != NOTHING}


def _only_maker(data: Data, kind: int) -> int:
    """Return what makes a thing. The walk knows one maker for each, so it must be the same everywhere."""
    units = [civilization.units[kind] for civilization in data.civs[1:]]
    makers = {maker for unit in units if unit for maker in _makers(unit)}
    if len(makers) > 1:
        raise UnreadableError(f"Thing {kind} has more than one maker: {sorted(makers)}. The walk cannot do that.")
    return makers.pop() if makers else NOTHING


def _commands(data: Data, technology: _Technology) -> Sequence[Command]:
    return data.effects[technology.effect_id].effect_commands if technology.effect_id != NOTHING else ()


def _technology(data: Data, number: int) -> _Row:
    raw = data.techs[number]
    commands = _commands(data, raw)
    enables = sorted({each.a for each in commands if each.type == SWITCH_ON and each.b == 1})
    upgrades = sorted({(each.a, each.b) for each in commands if each.type == UPGRADE})
    if raw.civ != NOTHING and (enables or upgrades):
        raise UnreadableError(f"Technology {number} brings something to one civilization. The walk cannot do that.")
    row: _Row = {
        "name": raw.name,
        "needs": [need for need in raw.required_techs if need != NOTHING],
        "count": raw.required_tech_count,
        "at": [place.location_id for place in raw.research_locations if place.location_id != NOTHING],
        "enables": enables,
        "upgrades": [list(pair) for pair in upgrades],
    }
    return {name: value for name, value in row.items() if value}


def _switched_on(data: Data) -> set[int]:
    """Return all that is there from the start or that a technology brings. Nobody can make the rest."""
    commands = [each for technology in data.techs for each in _commands(data, technology)]
    enabled = {kind for kind, unit in enumerate(data.civs[1].units) if unit and unit.enabled}
    return (
        enabled
        | {each.a for each in commands if each.type == SWITCH_ON and each.b == 1}
        | {each.b for each in commands if each.type == UPGRADE}
    )


def _thing(data: Data, kind: int, possible: set[int]) -> _Row | None:
    """Return a thing that somebody makes, or that starts a technology when it stands."""
    unit = data.civs[1].units[kind]
    if unit is None:
        return None
    maker = _only_maker(data, kind) if kind in possible else NOTHING
    starts = unit.building.tech_id if unit.building else NOTHING
    if maker == NOTHING and starts == NOTHING and kind not in KEPT_WITHOUT_A_MAKER:
        return None
    row: _Row = {"name": unit.name}
    if maker != NOTHING:
        row["at"] = maker
        if unit.enabled:
            row["on"] = True
    if starts != NOTHING:  # 0 is a technology too: that of the Dock.
        row["starts"] = starts
    return row


def tree_of(data: Data) -> str:
    """Return the text of tree.json: one line for each technology and each thing.

    Raises:
        UnreadableError: the data has something that the walk does not know.
    """
    technologies = {number: _technology(data, number) for number in range(len(data.techs))}
    possible = _switched_on(data)
    things = {kind: row for kind in range(len(data.civs[1].units)) if (row := _thing(data, kind, possible))}
    parts = {"techs": technologies, "objects": things}
    blocks = [
        f"  {json.dumps(name)}: {{\n"
        + ",\n".join(f'    "{number}": {json.dumps(row)}' for number, row in rows.items())
        + "\n  }"
        for name, rows in parts.items()
    ]
    return "{\n" + ",\n".join(blocks) + "\n}\n"


def read_data(path: Path) -> DatFile:
    """Open `empires2_x2_p1.dat` of Return of Rome.

    Raises:
        UnreadableError: the library cannot read it.
    """
    try:
        return DatFile.parse(str(path))  # pyright: ignore[reportUnknownMemberType] an untyped option
    except (OSError, ValueError, AssertionError, EOFError, zlib.error, struct.error) as problem:
        raise UnreadableError(f"The library cannot read {path} ({type(problem).__name__}).") from problem


def read_game_tree(path: Path) -> str:
    """Read the tree out of the game's data."""
    return tree_of(cast("Data", cast("object", read_data(path))))
