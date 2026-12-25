"""What things and technologies cost one player, after the bonuses that are done."""

from collections.abc import Iterable

from techtree.tree import FOOD, GOLD, STONE, WOOD, Command, Cost, Place, Technology, Thing, Tree

TO, PLUS, TIMES = 0, 1, 2  # How a number changes. Some effects say -1, with amounts that only make sense as "plus".
OF_THINGS = {0: TO, 4: PLUS, 5: TIMES}  # Commands that change an attribute of a thing.
ALLIED = 10  # The same command for the whole team has this much more.
CHANGE_TECHNOLOGY, TECHNOLOGY_COST, TECHNOLOGY_TIME = 8, 101, 103
ALL_COSTS, TRAINING_TIME = 100, 101  # Attributes of a thing.
COST_OF = {103: FOOD, 104: WOOD, 105: GOLD, 106: STONE}
EVERY = -1
TIME_OF_TECHNOLOGY = -1  # What a "change technology" can set, beside the resources 0 to 3.


def _changed(old: float, how: int, amount: float) -> float:
    return {TO: amount, TIMES: old * amount}.get(how, old + amount)


class Prices:
    """The costs and times of one player. Commands change them."""

    def __init__(self, tree: Tree) -> None:
        self.things: dict[int, dict[int, float]] = {n: dict[int, float](e.cost) for n, e in tree.things.items()}
        self.training: dict[int, float] = dict.fromkeys(tree.things, 1.0)
        self.technologies: dict[int, dict[int, float]] = {
            n: dict[int, float](e.cost) for n, e in tree.technologies.items()
        }
        self.times: dict[int, tuple[int, float] | None] = dict.fromkeys(tree.technologies)
        self.kinds: dict[int, list[int]] = {}
        for number, thing in tree.things.items():
            self.kinds.setdefault(thing.kind, []).append(number)

    def copy(self) -> "Prices":
        """Give prices that can change without changing these."""
        other = object.__new__(Prices)
        other.things = {n: dict(e) for n, e in self.things.items()}
        other.technologies = {n: dict(e) for n, e in self.technologies.items()}
        other.training, other.times, other.kinds = dict(self.training), dict(self.times), self.kinds
        return other

    def apply(self, commands: Iterable[Command]) -> None:
        """Do what the commands say about costs and times. All others are left out."""
        for command in commands:
            kind = command.kind - ALLIED if ALLIED <= command.kind < 2 * ALLIED else command.kind
            if kind in OF_THINGS:
                for number in [command.a] if command.a >= 0 else self.kinds.get(command.b, []):
                    self._thing(number, command.c, OF_THINGS[kind], command.d)
            elif kind in (CHANGE_TECHNOLOGY, TECHNOLOGY_COST, TECHNOLOGY_TIME) and command.a in self.technologies:
                self._technology(kind, command)

    def _thing(self, number: int, attribute: int, how: int, amount: float) -> None:
        cost = self.things.get(number)
        if cost is None:
            return
        if attribute == ALL_COSTS:
            self.things[number] = {kind: _changed(old, how, amount) for kind, old in cost.items()}
        elif attribute in COST_OF:
            resource = COST_OF[attribute]
            if resource in cost or how != TIMES:  # Nothing stays nothing when it is multiplied.
                cost[resource] = _changed(cost.get(resource, 0), how, amount)
        elif attribute == TRAINING_TIME and how == TIMES:
            self.training[number] *= amount

    def _technology(self, kind: int, command: Command) -> None:
        cost = self.technologies[command.a]
        if kind == TECHNOLOGY_COST:
            for resource in list(cost) if command.b == EVERY else [command.b]:
                if resource in cost or command.c != TIMES:
                    cost[resource] = _changed(cost.get(resource, 0), command.c, command.d)
        elif kind == TECHNOLOGY_TIME:
            self.times[command.a] = (command.c, command.d)
        elif command.b in cost:
            cost[command.b] = command.d
        elif command.b == TIME_OF_TECHNOLOGY:
            self.times[command.a] = (TO, command.d)

    def of_thing(self, number: int, thing: Thing, place: int = -1) -> tuple[Cost, int]:
        """Give the cost of a thing and its time in seconds at one place."""
        seconds = _seconds(thing.places, place) * self.training.get(number, 1.0)
        return _rounded(self.things.get(number, {})), round(seconds)

    def of_technology(self, number: int, technology: Technology, place: int = -1) -> tuple[Cost, int]:
        """Give the cost of a technology and its time in seconds at one place."""
        seconds = float(_seconds(technology.places, place))
        change = self.times.get(number)
        if change:
            seconds = _changed(seconds, *change)
        return _rounded(self.technologies.get(number, {})), round(seconds)

    def is_free(self, number: int) -> bool:
        """Say whether a technology costs nothing now."""
        return not _rounded(self.technologies.get(number, {}))


def _seconds(places: tuple[Place, ...], place: int) -> int:
    return next((each.seconds for each in places if place in (-1, each.thing)), 0)


def _rounded(cost: dict[int, float]) -> Cost:
    return {kind: round(amount) for kind, amount in cost.items() if round(amount) > 0}
