"""Compares what the walk finds with other lists of who has what: the game's own tree pages, and public data."""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

from techtree.game_data import DATA, GAMES
from techtree.rules import Game
from techtree.tree import Tree, UnreadableError
from techtree.walk import Player, is_shown


@dataclass(frozen=True)
class Says:
    """What a list says about one civilization, by number. It is silent about all others."""

    has: tuple[frozenset[int], frozenset[int]]  # Things, technologies.
    lacks: tuple[frozenset[int], frozenset[int]]


@dataclass(frozen=True)
class Difference:
    """One thing or technology that the list and the walk see differently."""

    what: str  # "thing" or "technology".
    number: int
    name: str
    we_have: bool
    peoples: tuple[str, ...]


_Node = TypedDict("_Node", {"Node ID": int, "Use Type": str, "Node Status": str}, total=False)


class _Page(TypedDict):
    civ_techs_buildings: list[_Node]
    civ_techs_units: list[_Node]


class _Listed(TypedDict):
    tech_tree_name: str


class _Civilizations(TypedDict):
    civilization_list: list[_Listed]


class _Public(TypedDict):
    civs: dict[str, dict[str, list[int]]]


def _says(nodes: Iterable[_Node]) -> Says:
    has: tuple[set[int], set[int]] = (set(), set())
    lacks: tuple[set[int], set[int]] = (set(), set())
    for node in nodes:
        side = lacks if node.get("Node Status") == "NotAvailable" else has
        side[node.get("Use Type") == "Tech"].add(node.get("Node ID", -1))
    return Says(
        (frozenset(has[0]), frozenset(has[1])),
        (frozenset(lacks[0] - has[0]), frozenset(lacks[1] - has[1])),
    )


def pages_of_the_game(installation: Path, tree: Tree) -> dict[str, Says]:
    """Read the pages that the game shows to players.

    Raises:
        UnreadableError: a page is missing or damaged.
    """
    folder = installation / GAMES[tree.game].folder / DATA
    try:
        listed = cast("_Civilizations", json.loads((folder / "civilizations.json").read_text(encoding="utf-8-sig")))
        found: dict[str, Says] = {}
        for name, people in tree.peoples.items():
            page = folder / "CivTechTrees" / f"{listed['civilization_list'][people.number]['tech_tree_name']}.json"
            read = cast("_Page", json.loads(page.read_text(encoding="utf-8-sig")))
            found[name] = _says([*read["civ_techs_buildings"], *read["civ_techs_units"]])
    except (OSError, ValueError, KeyError) as problem:
        raise UnreadableError(f"Cannot read the tree pages in {folder} ({type(problem).__name__}).") from problem
    return found


def public_data(path: Path) -> dict[str, Says]:
    """Read `data/data.json` of the project aoe2techtree. It lists only what a civilization has.

    Raises:
        UnreadableError: the file is missing or damaged.
    """
    try:
        civilizations = cast("_Public", json.loads(path.read_text(encoding="utf-8")))["civs"]
        lists = {
            name: (frozenset(each["Building"]) | frozenset(each["Unit"]), frozenset(each["Tech"]))
            for name, each in civilizations.items()
        }
    except (OSError, ValueError, KeyError) as problem:
        raise UnreadableError(f"Cannot read {path} ({type(problem).__name__}).") from problem
    things = frozenset[int]().union(*(each[0] for each in lists.values()))
    technologies = frozenset[int]().union(*(each[1] for each in lists.values()))
    return {name: Says(has, (things - has[0], technologies - has[1])) for name, has in lists.items()}


def compare(tree: Tree, says: dict[str, Says]) -> list[Difference]:
    """List where the walk and the other list differ, for the civilizations that both know."""
    found: dict[tuple[str, int, bool], list[str]] = {}
    for name in tree.peoples:
        if name not in says:
            continue
        reach = Player(tree, Game(name)).reach()
        # The lists name one form of a thing, and we may know another one with the same name.
        named = {tree.things[number].name for number in reach.things} - {""}
        same = frozenset(number for number, thing in tree.things.items() if thing.name in named) | reach.things
        shown = frozenset(number for number in reach.things if is_shown(tree, number))
        for index, (what, ours, all_ours) in enumerate(
            (("thing", shown, same), ("technology", reach.technologies, reach.technologies))
        ):
            for number in ours & says[name].lacks[index]:
                found.setdefault((what, number, True), []).append(name)
            for number in says[name].has[index] - all_ours:
                found.setdefault((what, number, False), []).append(name)
    return [
        Difference(what, number, _name(tree, what, number), ours, tuple(peoples))
        for (what, number, ours), peoples in sorted(found.items())
    ]


def _name(tree: Tree, what: str, number: int) -> str:
    each = tree.things.get(number) if what == "thing" else tree.technologies.get(number)
    return (each.name or each.inside) if each else "unknown"
