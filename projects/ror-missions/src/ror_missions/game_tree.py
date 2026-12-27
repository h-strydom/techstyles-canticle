"""Reads the technology tree of Return of Rome from the game's data into tree.json, for the walk in `limits`.

It has to run again after an update of the game that changes the tree (decision 0016).
"""

import json
import struct
import zlib
from collections.abc import Collection
from pathlib import Path
from typing import cast

from genieutils.datfile import DatFile  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.cursor import UnreadableError
from techtree import game_data
from techtree.rules import ENABLE, UPGRADE
from techtree.tree import Technology, Tree

NOTHING = -1
KEPT_WITHOUT_A_MAKER = (109, 118)  # The Town Center that stands from the start, and what builds.
GAME = "return-of-rome"

type _Row = dict[str, object]


def _only_maker(tree: Tree, kind: int) -> int:
    """Return what makes a thing. The walk knows one maker for each, so it must be the same everywhere."""
    changes = [people.changes[kind].places for people in tree.peoples.values() if kind in people.changes]
    makers = {place.thing for places in (tree.things[kind].places, *changes) for place in places} - {NOTHING}
    if len(makers) > 1:
        raise UnreadableError(f"Thing {kind} has more than one maker: {sorted(makers)}. The walk cannot do that.")
    return makers.pop() if makers else NOTHING


def _technology(number: int, technology: Technology, *, itself: bool) -> _Row:
    enables = sorted({each.a for each in technology.does if each.kind == ENABLE and each.b == 1})
    upgrades = sorted({(each.a, each.b) for each in technology.does if each.kind == UPGRADE})
    if technology.people != NOTHING and (enables or upgrades):
        raise UnreadableError(f"Technology {number} brings something to one civilization. The walk cannot do that.")
    row: _Row = {
        "name": technology.inside,
        "needs": list(technology.needs),
        "count": technology.enough,
        "at": [place.thing for place in technology.places],
        "enables": enables,
        "upgrades": [list(pair) for pair in upgrades],
        "itself": itself,
    }
    return {name: value for name, value in row.items() if value}


def _switched_on(tree: Tree) -> set[int]:
    """Return all that is there from the start or that a technology brings. Nobody can make the rest."""
    commands = [each for technology in tree.technologies.values() for each in technology.does]
    return (
        {kind for kind, thing in tree.things.items() if thing.on}
        | {each.a for each in commands if each.kind == ENABLE and each.b == 1}
        | {each.b for each in commands if each.kind == UPGRADE}
    )


def _thing(tree: Tree, kind: int, possible: set[int]) -> _Row | None:
    """Return a thing that somebody makes, or that starts a technology when it stands."""
    thing = tree.things[kind]
    maker = _only_maker(tree, kind) if kind in possible else NOTHING
    if maker == NOTHING and thing.starts == NOTHING and kind not in KEPT_WITHOUT_A_MAKER:
        return None
    row: _Row = {"name": thing.inside}
    if maker != NOTHING:
        row["at"] = maker
        if thing.on:
            row["on"] = True
    if thing.starts != NOTHING:  # 0 is a technology too: that of the Dock.
        row["starts"] = thing.starts
    if thing.cost and maker != NOTHING:
        row["cost"] = [thing.cost.get(resource, 0) for resource in range(4)]
    return row


def text_of(tree: Tree, by_itself: Collection[int] = ()) -> str:
    """Return the text of tree.json: one line for each technology and each thing, and only what the walk needs.

    `by_itself` names the technologies that have a place and that nobody researches (`_by_itself`).

    Raises:
        UnreadableError: the data has something that the walk does not know.
    """
    technologies = {
        number: _technology(number, each, itself=number in by_itself) for number, each in tree.technologies.items()
    }
    possible = _switched_on(tree)
    things = {kind: row for kind in sorted(tree.things) if (row := _thing(tree, kind, possible))}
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


def _by_itself(data: DatFile) -> set[int]:
    """Give the technologies that have a place and happen as soon as they can.

    They cost nothing, take no time and have no button there, so nobody could click them. Such are the Scout Ship, the
    Cavalry and the Chariot Archer. The free Elephant Archer has a button, and is researched.
    """
    return {
        number
        for number, technology in enumerate(data.techs)
        if (places := [each for each in technology.research_locations if each.location_id >= 0])
        and not any(cost.type >= 0 and cost.amount for cost in technology.resource_costs)
        and not any(each.research_time or each.button_id for each in places)
    }


def read_game_tree(path: Path) -> str:
    """Read the tree out of the game's data. The names in it are the makers' own, so it needs no list of texts."""
    raw = read_data(path)
    data = cast("game_data.Data", cast("object", raw))
    names = [(str(number), "") for number in range(len(data.civs))]
    return text_of(game_data.tree_of(data, GAME, names, {}), _by_itself(raw))
