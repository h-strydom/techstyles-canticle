"""Turns the tree into plain rules for one player: "you have this when you have those".

First it does what happens to him by himself at the start: his civilization, his allies, and the technologies that need
nothing. After that each rule only adds something, so that one walk finds everything (`walk`).
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from functools import cached_property
from typing import NamedTuple

from techtree.prices import ALLIED, CHANGE_TECHNOLOGY, TECHNOLOGY_COST, Prices
from techtree.tree import BUILDING, Command, Cost, People, Place, Technology, Thing, Tree

SET, CHANGE_RESOURCE, ENABLE, UPGRADE, MULTIPLY, SPAWN, FORBID = 0, 1, 2, 3, 5, 7, 102
PLACE, WHICH_PLACE = 42, 158  # Attributes of a thing: where it is made, and which of its places that changes.
ADD_PLACE = 32767  # Multiplying "which" by this means a new place behind the last one.
AVAILABLE = 126  # Another attribute: the heroes of a few civilizations come this way.
# No other data says so: with this resource the game lets a player build one more town center in the second age.
CENTERS = 218
PLACE_OF_TECHNOLOGY, STATE_OF_TECHNOLOGY = 4, 12
# The mode "all technologies". A technology with 1 is there in every mode, and one with -1 only in this one. The makers'
# names say so, and only so do regional units stay with their civilizations.
FULL_TREE, ONLY_FULL_TREE = 1, -1


class Node(NamedTuple):
    """Something that a player has or not.

    `have` a thing. `may` make a thing. `stand`: a building in any of its forms. `known`: a technology.
    """

    what: str
    number: int


class Rule(NamedTuple):
    """`gives` comes when all of `needs` are there, and `enough` of `some`."""

    gives: Node
    needs: tuple[Node, ...]
    how: str
    some: tuple[Node, ...] = ()
    enough: int = 0
    cost: Cost = {}  # noqa: RUF012 nothing changes it
    seconds: int = 0
    place: int = -1


MADE, RESEARCHED, FREE, BY_ITSELF, UPGRADED = "made", "researched", "free", "by itself", "upgraded"
WITH_ANOTHER, GIVEN, FIRST_CENTER, STANDING = "comes with another", "given", "first town center", "stands"
SWITCHABLE = (MADE, FIRST_CENTER)  # The ways that a switched-off thing closes.


@dataclass(frozen=True)
class Game:
    """The choices before the match that change the tree."""

    people: str = ""  # Empty: nobody's bonuses, and nothing is lacking.
    allies: tuple[str, ...] = ()
    mode: int = 0  # A number that the data uses, such as 26. What it stands for is mostly not known.


class Rules:
    """The rules of one player, and what he pays."""

    def __init__(self, tree: Tree, game: Game) -> None:
        self.tree: Tree = tree
        self.game: Game = game
        self.people: People = tree.people(game.people) if game.people else People(-1)
        self.prices: Prices = Prices(tree)
        self.things: dict[int, Thing] = {
            number: replace(thing, on=change.on, places=change.places) if change else thing
            for number, thing in tree.things.items()
            for change in (self.people.changes.get(number),)
        }
        self.technologies: dict[int, Technology] = {
            number: each for number, each in tree.technologies.items() if self._mine(each)
        }
        self.forms: dict[int, int] = _forms(tree)
        self.off: set[int] = set()  # Technologies that he never gets.
        self.kept: set[int] = set()  # Technologies that a civilization switches on. That is stronger.
        self.at_start: set[int] = set()
        self.replaced: dict[int, int] = {}  # Things that another one stands for from the first second.
        self._begin()
        self.rules: list[Rule] = list(self._all())

    def _mine(self, technology: Technology) -> bool:
        if technology.people not in (-1, self.people.number):
            return False
        mode = technology.mode
        if mode == ONLY_FULL_TREE:
            return self.game.mode == FULL_TREE
        return mode in (0, FULL_TREE, self.game.mode) or (mode < 0 and -mode != self.game.mode)

    def _begin(self) -> None:
        """Do what the civilization, the allies and the first technologies change before the player does anything."""
        allies = [self.tree.people(name) for name in self.game.allies]
        self._change([*self.people.tree, *self.people.team, *(c for ally in allies for c in ally.team)])
        self._change(c for ally in allies for c in ally.tree if ALLIED <= c.kind < 2 * ALLIED)
        built = {thing.starts for thing in self.tree.things.values()}
        first = {n for n, e in self.technologies.items() if not e.needs and not e.places and n not in built}
        while fresh := self._ready(first):
            for number in sorted(fresh):
                if number not in self.off:  # One of the others may have switched it off just now.
                    self.at_start.add(number)
                    self._change(self.technologies[number].does)

    def _ready(self, first: set[int]) -> set[int]:
        """Give the technologies that happen now by themselves."""
        return {
            number
            for number, technology in self.technologies.items()
            if number not in self.at_start | self.off
            and self.by_itself(number)
            and (number in first if not technology.needs else True)
            and sum(each in self.at_start for each in technology.needs) >= technology.enough
        }

    def by_itself(self, number: int) -> bool:
        """Say whether a technology is done as soon as it can be. One without a place that costs something never is."""
        return not self.technologies[number].places and self.prices.is_free(number)

    def _change(self, commands: Iterable[Command]) -> None:
        listed = list(commands)
        self.prices.apply(listed)
        which = 0
        for each in listed:
            kind = each.kind - ALLIED if ALLIED <= each.kind < 2 * ALLIED else each.kind
            command = each._replace(kind=kind)
            if kind == FORBID:
                self.off |= {int(command.d)} - self.kept
            elif kind == UPGRADE and command.b in self.things:
                self.replaced[command.a] = command.b
            elif self._brought(command) in self.things:
                number = self._brought(command)
                self.things[number] = replace(self.things[number], on=True)
            elif kind == ENABLE and command.a in self.things:
                self.things[command.a] = replace(self.things[command.a], on=False)
            elif kind == CHANGE_TECHNOLOGY and command.a in self.technologies:
                self._change_technology(command)
            elif command.c == WHICH_PLACE and (kind == SET or (kind, command.d) == (MULTIPLY, ADD_PLACE)):
                which = int(command.d)
            elif kind == SET and command.c == PLACE and command.a in self.things:
                thing = self.things[command.a]
                self.things[command.a] = replace(thing, places=_moved(thing.places, which, int(command.d)))

    def _change_technology(self, command: Command) -> None:
        technology = self.technologies[command.a]
        if command.b == STATE_OF_TECHNOLOGY and command.d > 0:
            self.kept.add(command.a)
            self.off.discard(command.a)
        elif command.b == STATE_OF_TECHNOLOGY:
            self.off.add(command.a)
        elif command.b == PLACE_OF_TECHNOLOGY:
            places = _moved(technology.places, max(command.c, 0), int(command.d))
            self.technologies[command.a] = replace(technology, places=places)

    def choices(self) -> list[tuple[int, ...]]:
        """Give the technologies of which a player can have only one at a time. A walk finds each of them."""
        found: set[tuple[int, ...]] = set()
        for number, technology in self.technologies.items():
            others = {int(c.d) for c in technology.does if c.kind == FORBID} & set(self.technologies)
            others = {each for each in others - self.off if self.technologies[each].places}
            if technology.places and number not in self.off and others - {number}:
                found.add(tuple(sorted(others | {number})))
        return sorted(found)

    def stand(self, number: int) -> Node:
        """Give the node of a building in any of its forms."""
        return Node("stand", self.forms.get(number, number))

    def _all(self) -> Iterator[Rule]:
        for number, thing in self.things.items():
            yield from self._thing(number, thing)
        for number, technology in self.technologies.items():
            if number not in self.off:
                yield from self._technology(number, technology)
                yield from self._effects(number, technology.does)
        for villager in self.tree.villagers:
            yield Rule(self.stand(self.tree.builder), (Node("have", villager),), WITH_ANOTHER)

    def _thing(self, number: int, thing: Thing) -> Iterator[Rule]:
        have, may = Node("have", number), Node("may", number)
        yield Rule(self.stand(number), (have,), WITH_ANOTHER)
        if thing.on:
            yield Rule(Node("may", self._now(number, self.replaced)), (), BY_ITSELF)
        for place in thing.places:
            if place.thing >= 0 and number != self.tree.builder and number not in self.without_button:
                cost, seconds = self.prices.of_thing(number, thing, place.thing)
                yield Rule(have, (may, self.stand(place.thing)), MADE, (), 0, cost, seconds, place.thing)
        for other in thing.becomes:
            if other in self.things:
                yield Rule(Node("have", other), (have,), WITH_ANOTHER)
        for other in thing.builds:
            if other in self.things:
                cost, seconds = self.prices.of_thing(other, self.things[other])
                yield Rule(Node("have", other), (Node("may", other), have), MADE, (), 0, cost, seconds, number)
        if thing.starts in self.technologies and thing.starts not in self.off:
            yield Rule(Node("known", thing.starts), (have,), BY_ITSELF)

    def _technology(self, number: int, technology: Technology) -> Iterator[Rule]:
        known = Node("known", number)
        some = tuple(Node("known", each) for each in technology.needs)
        if number in self.at_start:
            yield Rule(known, (), BY_ITSELF)
        elif technology.needs and self.by_itself(number):
            yield Rule(known, (), BY_ITSELF, some, technology.enough)
        elif technology.needs and not technology.places:
            for other in self._freed(number):
                yield Rule(known, (Node("known", other),), BY_ITSELF, some, technology.enough)
        for place in technology.places:
            cost, seconds = self.prices.of_technology(number, technology, place.thing)
            how = RESEARCHED if cost or seconds else FREE
            yield Rule(known, (self.stand(place.thing),), how, some, technology.enough, cost, seconds, place.thing)

    def _freed(self, number: int) -> Iterator[int]:
        """Give the technologies that take away the price of one that happens by itself when it costs nothing."""
        for other, technology in self.technologies.items():
            about = [e for e in technology.does if e.a == number and e.kind in (CHANGE_TECHNOLOGY, TECHNOLOGY_COST)]
            if about and other not in self.off:
                prices = self.prices.copy()
                prices.apply(about)
                if prices.is_free(number):
                    yield other

    @cached_property
    def without_button(self) -> frozenset[int]:
        """Give the things that no menu shows, when nothing else has their name. Others are only another form."""
        shown = {thing.called for thing in self.tree.things.values() if thing.button}
        return frozenset(n for n, e in self.tree.things.items() if not e.button and e.called and e.called not in shown)

    def _upgrades(self, commands: Iterable[Command]) -> dict[int, int]:
        return {c.a: c.b for c in commands if c.kind == UPGRADE and c.b in self.things}

    def _along_with(self, number: int) -> list[int]:
        """Give the technologies with upgrades that come by themselves in the same moment as this one, or before."""
        needs = self._possible_needs(number)
        if not needs or self.technologies[number].enough < len(needs) or not self.by_itself(number):
            return []
        return [
            other
            for other in self._upgrading
            if other != number and len(needs & self._possible_needs(other)) >= self.technologies[other].enough
        ]

    @cached_property
    def _upgrading(self) -> list[int]:
        return [
            number
            for number, technology in self.technologies.items()
            if technology.needs
            and number not in self.off
            and self._upgrades(technology.does)
            and self.by_itself(number)
        ]

    def _possible_needs(self, number: int) -> set[int]:
        return {each for each in self.technologies[number].needs if each in self.technologies and each not in self.off}

    def _brought(self, command: Command) -> int:
        """Give the thing that a command makes it possible to make, or -1. Some data has -1 where others have 1."""
        kind, a, b, c, d = command
        if (kind == ENABLE and b != 0) or (kind == SET and c == AVAILABLE and d > 0):
            return a
        return self.tree.foundation if (kind, a) == (CHANGE_RESOURCE, CENTERS) and d > 0 else -1

    @staticmethod
    def _now(number: int, replaced: dict[int, int]) -> int:
        """Give what the player gets when the game brings this thing."""
        passed: set[int] = set()
        while number in replaced and number not in passed:
            passed.add(number)
            number = replaced[number]
        return number

    def _effects(self, number: int, commands: Iterable[Command]) -> Iterator[Rule]:
        known = Node("known", number)
        listed = list(commands)
        at_once = self.replaced | self._upgrades(listed)
        for other in self._along_with(number) if any(self._brought(each) >= 0 for each in listed) else ():
            at_once |= self._upgrades(self.technologies[other].does)
        for command in listed:
            if self._brought(command) in self.things:
                yield Rule(Node("may", self._now(self._brought(command), at_once)), (known,), BY_ITSELF)
            elif command.kind == UPGRADE and command.b in self.things:
                yield Rule(Node("may", command.b), (known, Node("may", command.a)), BY_ITSELF)
                yield Rule(Node("have", command.b), (known, Node("have", command.a)), UPGRADED)
            elif command.kind == SPAWN and command.a in self.things:
                yield Rule(Node("have", command.a), (known, self.stand(command.b)), GIVEN)
            elif command.kind == SET and command.c == PLACE and command.a in self.things and command.d >= 0:
                thing, place = self.things[command.a], int(command.d)
                cost, seconds = self.prices.of_thing(command.a, thing)
                needs = (known, Node("may", command.a), self.stand(place))
                yield Rule(Node("have", command.a), needs, MADE, (), 0, cost, seconds, place)


def _moved(places: tuple[Place, ...], which: int, to: int) -> tuple[Place, ...]:
    """Give the places with one of them changed. A new one after the last is added."""
    if which >= len(places):
        return (*places, Place(to, places[0].seconds if places else 0))
    return tuple(Place(to, each.seconds) if index == which else each for index, each in enumerate(places))


def _forms(tree: Tree) -> dict[int, int]:
    """Say for each form of a building which one stands for all of them. An upgrade joins two forms."""
    first: dict[int, int] = {}

    def of(number: int) -> int:
        while number in first:
            number = first[number]
        return number

    for technology in tree.technologies.values():
        for command in technology.does:
            if command.kind == UPGRADE and {command.a, command.b} <= set(tree.things):
                old, new = of(command.a), of(command.b)
                same = tree.things[command.a].group == tree.things[command.b].group == BUILDING
                if same and old != new:
                    first[max(old, new)] = min(old, new)
    return {number: of(number) for number in first}
