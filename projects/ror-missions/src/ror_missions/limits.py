"""Checks that a player cannot reach what the original forbids him.

The tool `techtree` walks the tree of Return of Rome from what stands on the map: who makes what, what a technology
needs and brings, and how a building changes with the ages. tree.json holds that tree, read from the game's data of
build 101.103.57257.
A bonus of a civilization brings no unit and no building there, so the walk is the same for all of them.
A Priest can also convert what others own. That way in is open in the original too, and the walk does not follow it.
"""

import json
from collections.abc import Collection, Iterable
from dataclasses import dataclass, field, replace
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.conversion import switched
from ror_missions.written import Taker
from techtree.rules import ENABLE, MADE, UPGRADE
from techtree.switches import Switch, getting
from techtree.tree import BUILDING, UNIT, Age, Command, Place, Technology, Thing, Tree
from techtree.walk import Off, Player, Reach, Start

BUILDER = 118  # What makes buildings. Any villager is one.
VILLAGERS = (83, 293)
STANDING_CENTER, FOUNDATION = 109, 621  # The one that stands, and the one that villagers build.
STONE_AGE = 100  # The ages have the technologies 100 to 103.


class _Thing(TypedDict, total=False):
    name: str
    at: int
    starts: int
    on: bool
    cost: list[int]  # Food, wood, stone and gold.


class _Technology(TypedDict, total=False):
    name: str
    needs: list[int]
    count: int
    at: list[int]
    enables: list[int]
    upgrades: list[list[int]]
    itself: bool  # It has a place, and nobody researches it: it happens as soon as it can.


@dataclass
class Limits:
    """What is wrong with the limits of a player, and what the game must still show us."""

    wrong: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _thing(number: int, row: _Thing) -> Thing:
    building = row.get("at") == BUILDER or number == STANDING_CENTER
    return Thing(
        name=row.get("name", str(number)),
        group=BUILDING if building else UNIT,
        places=(Place(row["at"], 0),) if "at" in row else (),
        on=row.get("on", False),
        starts=row.get("starts", -1),
        becomes=(STANDING_CENTER,) if number == FOUNDATION else (),
    )


def _technology(row: _Technology) -> Technology:
    return Technology(
        name=row.get("name", ""),
        needs=tuple(row.get("needs", ())),
        enough=row.get("count", 0),
        places=tuple(Place(place, 0) for place in row.get("at", ())),
        does=(
            *(Command(ENABLE, kind, 1, -1, 0.0) for kind in row.get("enables", ())),
            *(Command(UPGRADE, old, new, -1, 0.0) for old, new in row.get("upgrades", ())),
        ),
    )


@cache
def _raw() -> dict[str, dict[str, object]]:
    text = files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")
    return cast("dict[str, dict[str, object]]", json.loads(text))


@cache
def _tree() -> Tree:
    """Give tree.json in the form of the tool that walks it."""
    raw = _raw()
    return Tree(
        game="return-of-rome",
        source="",
        ages=tuple(Age("", STONE_AGE + number) for number in range(4)),
        center=STANDING_CENTER,
        foundation=FOUNDATION,
        builder=BUILDER,
        villagers=VILLAGERS,
        things={int(number): _thing(int(number), cast("_Thing", row)) for number, row in raw["objects"].items()},
        technologies={int(number): _technology(cast("_Technology", row)) for number, row in raw["techs"].items()},
        peoples={},
    )


def price(kind: int) -> tuple[int, int, int, int]:
    """Give the food, wood, stone and gold that one of a thing costs, by the game's data."""
    row = cast("_Thing", _raw()["objects"][str(kind)])
    food, wood, stone, gold = row.get("cost", [0, 0, 0, 0])
    return food, wood, stone, gold


def later_forms(kind: int) -> set[int]:
    """Give every form that a thing can still grow into, such as the Barracks of a later age."""
    grows = [
        (command.a, command.b)
        for technology in _tree().technologies.values()
        for command in technology.does
        if command.kind == UPGRADE
    ]
    found: set[int] = set()
    todo = [kind]
    while todo:
        form = todo.pop()
        new = {new for old, new in grows if old == form} - found
        found |= new
        todo += new
    return found


def researched_at(technology: int) -> int:
    """Return the building where a technology is researched, in its first form."""
    (place,) = _tree().technologies[technology].places
    return place.thing


def needed(technology: int) -> tuple[int, ...]:
    """Give what a technology asks for before it can be researched."""
    return tuple(_tree().technologies[technology].needs)


@dataclass(frozen=True)
class _Walk:
    """Everything that a player can come to have, when time and resources do not matter."""

    player: Player
    reach: Reach
    made: set[int]


def _walk(standing: Collection[int], taker: Taker) -> _Walk:
    tree = _tree()
    off = Off(
        frozenset((*taker.without_units, *taker.without_buildings)),
        frozenset(taker.without_technologies),
    )
    there = tuple(sorted(set(standing) & set(tree.things)))
    player = Player(tree, start=Start(min(taker.age, len(tree.ages) - 1), there, first_center=False))
    reach = player.reach(off)
    made = {
        kind
        for kind in reach.things
        if any(way.how == MADE for way in getting(player, Switch("", "", Off(frozenset({kind}))), off))
    }
    return _Walk(player, reach, made)


def reachable(taker: Taker, standing: Collection[int]) -> set[int]:
    """Return the ids of all that a player can come to build and train."""
    return _walk(standing, taker).made


def researched(taker: Taker, standing: Collection[int]) -> list[str]:
    """Return the names of the technologies that a player can come to research at a building."""
    reach = _walk(standing, taker).reach
    return sorted(
        row.name for number, row in _tree().technologies.items() if row.places and number in reach.technologies
    )


def last_age(taker: Taker, standing: Collection[int]) -> int:
    """Return the last age that the limits leave open to a player who has villagers, whether he has them or not."""
    tree = _tree()
    off = Off(
        frozenset((*taker.without_units, *taker.without_buildings)),
        frozenset(taker.without_technologies),
    )
    there = tuple(sorted({*standing, VILLAGERS[0]} & set(tree.things)))
    start = min(taker.age, len(tree.ages) - 1)
    reach = Player(tree, start=Start(start, there)).reach(off)
    return max([start, *(each - STONE_AGE for each in reach.technologies if 0 <= each - STONE_AGE < len(tree.ages))])


def _names(kinds: Iterable[int]) -> str:
    return ", ".join(sorted(_tree().things[kind].name for kind in kinds))


def check_limits(forbidden: tuple[str, ...], taker: Taker, standing: Collection[int]) -> Limits:
    """Compare what a player can come to have with what the original forbids: buildings and ages, by their names."""
    found = Limits()
    walk = _walk(standing, taker)
    stand = walk.player.rules.stand  # The same for all forms of a building.
    for name in forbidden:
        trunk = set(switched((name,), "buildings"))
        built = walk.made & trunk
        if built:
            found.wrong.append(f"{name} is forbidden, and he can still build {_names(built)}.")
        makers = trunk | ({STANDING_CENTER} if name == "Town Center" else set[int]())
        reached = {kind for kind in walk.made if makers & {place.thing for place in _tree().things[kind].places}}
        if {stand(kind) for kind in makers} & {stand(kind) for kind in standing}:
            found.notes.append(
                f"{name} is forbidden and one stands. It should go on working. Its units: {_names(reached) or 'none'}"
            )
        elif reached:
            found.wrong.append(f"{name} is forbidden, and he can still make {_names(reached)}.")
        for age in switched((name,), "technologies"):
            if STONE_AGE <= age <= STONE_AGE + taker.age:
                found.notes.append(f"{name} is forbidden, and he starts in it or after it.")
            elif age in walk.reach.technologies:
                found.wrong.append(f"{name} is forbidden, and he can still reach it.")
    return found


def _bare(taker: Taker, standing: Collection[int], builds: Collection[int], researches: Collection[int]) -> _Walk:
    """Walk the tree as an opponent of ours does: with what stands, what he builds and what he researches, no more."""
    tree = _tree()
    buildings = {number for number, thing in tree.things.items() if thing.group == BUILDING}
    built = {form for kind in builds for form in (kind, *later_forms(kind))}
    itself = {int(number) for number, row in _raw()["techs"].items() if cast("_Technology", row).get("itself")}
    unasked = {number for number, each in tree.technologies.items() if each.places} - itself - set(researches)
    if taker.age >= len(tree.ages):
        unasked = set[int]()
    bare = replace(
        taker,
        without_buildings=(*taker.without_buildings, *(buildings - built - set(standing))),
        without_technologies=(*taker.without_technologies, *unasked),
    )
    there = [kind for kind in standing if kind in buildings or kind in VILLAGERS]
    return _walk(there, bare)


def trainable(
    taker: Taker, standing: Collection[int], builds: Collection[int], researches: Collection[int]
) -> set[int]:
    """Return what an opponent of ours can train.

    A technology with a place is done only when his script asks for it, unless it happens by itself. Who starts after
    the Iron Age has all of them. `check_limits` asks the other way round, what a player could ever reach, and there he
    researches everything.
    """
    return set(_bare(taker, standing, builds, researches).reach.things)


def studied(taker: Taker, standing: Collection[int], builds: Collection[int], researches: Collection[int]) -> set[int]:
    """Return the technologies that such an opponent comes to have, with those that he asks for and can get."""
    return set(_bare(taker, standing, builds, researches).reach.technologies)
