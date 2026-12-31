"""Takes the units that a piece lets a player train from the data of the game: `python -m crucible.civs.elites TREE`.

`TREE` is the file that `techtree make` writes. The results are `data/elites.json`, for the units with an Elite form,
and `data/trained.json`, for those without. Take them anew with every version of the game that `data/game.json` names,
together with `data/lacks.json`.
"""

import json
import sys
from pathlib import Path
from typing import TypedDict

from crucible.civs.load import DATA, Catalogue, load
from techtree.tree import People, Technology, Tree
from techtree.tree import load as load_tree

_SWITCH, _UPGRADE = 2, 3  # The numbers of two effects in the game's data.
_CASTLE = 82


class Found(TypedDict):
    """What `elites.json` holds about one unit."""

    research: int
    made_by: list[int]
    units: list[int]
    at: int
    places: list[tuple[int, int]]
    does: list[tuple[int, int, int, int, float]]


def _switches_on(technology: Technology, people: int, units: set[int]) -> list[int]:
    if technology.people != people:
        return []
    return [each.a for each in technology.does if each.kind == _SWITCH and each.a in units and each.b != 0]


def _places(tree: Tree, elite: Technology, building: int) -> list[tuple[int, int]]:
    """Give each form that the research upgrades from or to, if `building` trains it, and as which of its places."""
    forms = sorted({unit for each in elite.does if each.kind == _UPGRADE for unit in (each.a, each.b)})
    return [
        (unit, place)
        for unit in forms
        if unit in tree.things
        for place, where in enumerate(tree.things[unit].places)
        if where.thing == building
    ]


def _of(tree: Tree, forms: set[int]) -> Found | None:
    """Find the research that upgrades to one of these forms, and what lets its civilization train the unit."""
    found = [
        (number, each)
        for number, each in tree.technologies.items()
        if any(c.kind == _UPGRADE and c.b in forms for c in each.does) and each.name.startswith("Elite ")
    ]
    if not found:
        return None
    ((research, elite),) = found
    upgraded = {c.a for c in elite.does if c.kind == _UPGRADE}
    on = {n: _switches_on(each, elite.people, upgraded) for n, each in tree.technologies.items()}
    return {
        "research": research,
        "made_by": sorted(n for n, units in on.items() if units),
        "units": sorted({unit for units in on.values() for unit in units}),
        "at": elite.places[0].thing,
        "places": _places(tree, elite, elite.places[0].thing),
        "does": [(c.kind, c.a, c.b, c.c, c.d) for c in elite.does],
    }


def take(tree: Tree, catalogue: Catalogue) -> dict[str, Found]:
    """Give what the data says about each unit piece with an Elite form, by the first unit that the piece names."""
    found: dict[str, Found] = {}
    for piece in catalogue.pieces.values():
        for effect in piece.versions["normal"]:
            elites = [name for name in effect.on if name.startswith("Elite ")]
            if effect.do != "train" or not elites:
                continue
            forms = {number for name in elites for number in catalogue.things[name]}
            if unit := _of(tree, forms):
                found[effect.on[0]] = unit
    return found


class FoundTrained(TypedDict):
    """What `trained.json` holds about one unit."""

    at: int
    age: int
    places: list[tuple[int, int]]


def _age(tree: Tree, number: int, people: int, seen: tuple[int, ...] = ()) -> int | None:
    """Give the age from which this civilization can have a technology, or nothing if it never can."""
    ages = {each.technology: place for place, each in enumerate(tree.ages)}
    if number in ages:
        return ages[number]
    technology = tree.technologies.get(number)
    if technology is None or number in seen or technology.people not in (-1, people):
        return None
    found = [_age(tree, each, people, (*seen, number)) for each in technology.needs if each >= 0]
    had = sorted(each for each in found if each is not None)
    if technology.enough <= 0 or not had:
        return 0
    return had[min(technology.enough, len(had)) - 1]


def _unit_age(tree: Tree, unit: int, people: People) -> int | None:
    """Give the age of the earliest technology that switches a unit on or upgrades to it, if one does."""
    found = [
        _age(tree, number, people.number)
        for number, each in tree.technologies.items()
        if each.people in (-1, people.number)
        and any(
            (c.kind == _SWITCH and c.a == unit and c.b != 0) or (c.kind == _UPGRADE and c.b == unit) for c in each.does
        )
    ]
    return min((each for each in found if each is not None), default=None)


def take_trained(tree: Tree, catalogue: Catalogue) -> dict[str, FoundTrained]:
    """Give where each unit without an Elite form is trained that a piece lets a player train."""
    found: dict[str, FoundTrained] = {}
    for piece in catalogue.pieces.values():
        for effect in piece.versions["normal"]:
            if effect.do != "train" or any(name.startswith("Elite ") for name in effect.on):
                continue
            places = [
                (where.thing, unit, place)
                for name in effect.on
                for unit in catalogue.things[name]
                for place, where in enumerate(tree.things[unit].places if unit in tree.things else ())
                if where.thing >= 0
            ]
            if places:
                building = places[0][0]
                people = tree.people(piece.civ)
                # The latest of its forms: the Flemish Militia that is trained comes with the research of the others.
                forms = [_unit_age(tree, unit, people) for name in effect.on for unit in catalogue.things[name]]
                age = max(each for each in forms if each is not None)
                found[effect.on[0]] = {
                    "at": building,
                    "age": 0 if building == _CASTLE else age,  # of the Castle, its standing is age enough
                    "places": [(unit, place) for at, unit, place in places if at == building],
                }
    return found


def _write(name: str, game: str, units: dict[str, Found] | dict[str, FoundTrained]) -> None:
    lines = ",\n".join(f"  {json.dumps(key)}: {json.dumps(each)}" for key, each in sorted(units.items()))
    text = f'{{\n "version": {json.dumps(game)},\n "units": {{\n{lines}\n }}\n}}\n'
    _ = (DATA / name).write_text(text, encoding="utf-8")


def main(arguments: list[str] | None = None) -> None:
    """Write `data/elites.json` and `data/trained.json` from the tree of the current game."""
    (path,) = sys.argv[1:] if arguments is None else arguments
    catalogue = load()
    tree = load_tree(Path(path))
    units, trained = take(tree, catalogue), take_trained(tree, catalogue)
    _write("elites.json", catalogue.game, units)
    _write("trained.json", catalogue.game, trained)
    _ = sys.stdout.write(f"{len(units)} units with an Elite form, {len(trained)} without\n")


if __name__ == "__main__":
    main()
