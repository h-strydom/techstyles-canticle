"""Checks that a player cannot reach what the original forbids him.

It walks the tree of Return of Rome from what stands on the map: who makes what, what a technology needs and brings,
and how a building changes with the ages. tree.json holds that tree, read from the game's data of build 101.103.57257.
A bonus of a civilization brings no unit and no building there, so the walk is the same for all of them.
A Priest can also convert what others own. That way in is open in the original too, and the walk does not follow it.
"""

import json
from collections.abc import Collection, Iterable
from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.conversion import switched
from ror_missions.written import Taker

BUILDER = 118  # What makes buildings. Any villager is one.
VILLAGERS = (83, 293)
STANDING_CENTER = 109  # Villagers build another one, 621.
STONE_AGE = 100  # The ages have the technologies 100 to 103.


class _Thing(TypedDict, total=False):
    name: str
    at: int
    starts: int
    on: bool


class _Technology(TypedDict, total=False):
    name: str
    needs: list[int]
    count: int
    at: list[int]
    enables: list[int]
    upgrades: list[list[int]]


@dataclass(frozen=True)
class _Tree:
    things: dict[int, _Thing]
    technologies: dict[int, _Technology]


@dataclass
class Limits:
    """What is wrong with the limits of a player, and what the game must still show us."""

    wrong: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@cache
def _tree() -> _Tree:
    text = files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")
    raw = cast("dict[str, dict[str, object]]", json.loads(text))
    things = {int(number): cast("_Thing", each) for number, each in raw["objects"].items()}
    technologies = {int(number): cast("_Technology", each) for number, each in raw["techs"].items()}
    return _Tree(things, technologies)


@cache
def _forms() -> dict[int, int]:
    """Say for each form of a thing in a later age which one it began as."""
    after = {new: old for each in _tree().technologies.values() for old, new in each.get("upgrades", ())}

    def first(kind: int) -> int:
        while kind in after:
            kind = after[kind]
        return kind

    return {kind: first(kind) for kind in after}


def later_forms(kind: int) -> set[int]:
    """Give every form that a thing can still grow into, such as the Barracks of a later age."""
    found: set[int] = set()
    todo = [kind]
    while todo:
        form = todo.pop()
        new = {
            new
            for each in _tree().technologies.values()
            for old, new in each.get("upgrades", ())
            if old == form and new not in found
        }
        found |= new
        todo += new
    return found


def _first(kind: int) -> int:
    return _forms().get(kind, kind)


class _Walk:
    """Everything that a player can come to have, when time and resources do not matter."""

    def __init__(self, standing: Collection[int], age: int, off: Taker) -> None:
        self.off_things: set[int] = {*off.without_units, *off.without_buildings}
        self.off_technologies: set[int] = set(off.without_technologies)
        self.on: set[int] = {kind for kind, thing in _tree().things.items() if thing.get("on")}
        self.made: set[int] = set()
        self.present: set[int] = {_first(kind) for kind in standing}
        self.known: set[int] = set()
        for number in range(STONE_AGE, STONE_AGE + 1 + min(age, 3)):
            self._learn(number)
        for kind in standing:
            self._finish(kind)
        while self._step():
            pass

    def _learn(self, number: int) -> None:
        self.known.add(number)
        self.on.update(_tree().technologies.get(number, {}).get("enables", ()))

    def _finish(self, kind: int) -> None:
        self.present.add(_first(kind))
        if kind in VILLAGERS:
            self.present.add(BUILDER)
        starts = _tree().things.get(kind, {}).get("starts")
        if starts is not None and starts not in self.known:
            self._learn(starts)

    def _can_learn(self, technology: _Technology) -> bool:
        needs = technology.get("needs", [])
        places = technology.get("at", [])
        return sum(each in self.known for each in needs) >= technology.get("count", 0) and (
            any(_first(place) in self.present for place in places) or (not places and bool(needs))
        )

    def _upgrade(self) -> bool:
        """Bring the later form of all that is on, no matter what came first. Say whether something was new."""
        before = len(self.on)
        for number in self.known:
            for old, new in _tree().technologies.get(number, {}).get("upgrades", ()):
                if old in self.on:
                    self.on.add(new)
        return len(self.on) > before

    def _step(self) -> bool:
        """Make and learn what is possible now. Say whether something was new."""
        upgraded = self._upgrade()
        things = [
            kind
            for kind in self.on - self.made - self.off_things
            if _first(_tree().things.get(kind, {}).get("at", -1)) in self.present
        ]
        for kind in things:
            self.made.add(kind)
            self._finish(kind)
        learned = [
            number
            for number, technology in _tree().technologies.items()
            if number not in self.known | self.off_technologies and self._can_learn(technology)
        ]
        for number in learned:
            self._learn(number)
        return bool(upgraded or things or learned)


def reachable(taker: Taker, standing: Collection[int]) -> set[int]:
    """Return the ids of all that a player can come to build and train."""
    return _Walk(standing, taker.age, taker).made


def _names(kinds: Iterable[int]) -> str:
    return ", ".join(sorted(_tree().things[kind].get("name", str(kind)) for kind in kinds))


def check_limits(forbidden: tuple[str, ...], taker: Taker, standing: Collection[int]) -> Limits:
    """Compare what a player can come to have with what the original forbids: buildings and ages, by their names."""
    found = Limits()
    walk = _Walk(standing, taker.age, taker)
    for name in forbidden:
        trunk = set(switched((name,), "buildings"))
        built = walk.made & trunk
        if built:
            found.wrong.append(f"{name} is forbidden, and he can still build {_names(built)}.")
        makers = trunk | ({STANDING_CENTER} if name == "Town Center" else set[int]())
        reached = {kind for kind in walk.made if _tree().things[kind].get("at") in makers}
        if trunk & {_first(kind) for kind in standing} or (name == "Town Center" and STANDING_CENTER in standing):
            found.notes.append(
                f"{name} is forbidden and one stands. It should go on working. Its units: {_names(reached) or 'none'}"
            )
        elif reached:
            found.wrong.append(f"{name} is forbidden, and he can still make {_names(reached)}.")
        for age in switched((name,), "technologies"):
            if age <= STONE_AGE + taker.age:
                found.notes.append(f"{name} is forbidden, and he starts in it or after it.")
            elif age in walk.known:
                found.wrong.append(f"{name} is forbidden, and he can still reach it.")
    return found
