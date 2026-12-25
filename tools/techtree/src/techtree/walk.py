"""Finds all that a player can come to have, when time and resources do not matter."""

from collections import deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import cached_property

from techtree.rules import (
    BY_ITSELF,
    FIRST_CENTER,
    FORBID,
    STANDING,
    SWITCHABLE,
    WITH_ANOTHER,
    Game,
    Node,
    Rule,
    Rules,
)
from techtree.tree import GROUPS, TECHNOLOGY, Tree


@dataclass(frozen=True)
class Off:
    """What a scenario switches off, by number."""

    things: frozenset[int] = frozenset()
    technologies: frozenset[int] = frozenset()

    def __or__(self, other: "Off") -> "Off":
        return Off(self.things | other.things, self.technologies | other.technologies)

    def __sub__(self, other: "Off") -> "Off":
        return Off(self.things - other.things, self.technologies - other.technologies)

    def closes(self, rule: Rule) -> bool:
        """Say whether this way is closed. Existing things still change, and what comes with them still comes."""
        what, number = rule.gives
        if what == "known":
            return number in self.technologies
        return what == "have" and number in self.things and rule.how in SWITCHABLE


NOTHING_OFF = Off()


@dataclass(frozen=True)
class Start:
    """What a player has when the match begins."""

    age: int = 0
    standing: tuple[int, ...] | None = None  # None: a town center and a villager.
    known: tuple[int, ...] = ()
    finished: bool = False  # He begins after the last age, with all technologies done.
    first_center: bool = True  # Without a town center, his villagers can found one at once.


@dataclass(frozen=True)
class Reach:
    """All that a player can come to have, each with the first way that was found."""

    tree: Tree
    ways: dict[Node, Rule]
    off: Off

    @cached_property
    def things(self) -> frozenset[int]:
        """Give the numbers of all things that he can have."""
        return frozenset(number for what, number in self.ways if what == "have")

    @cached_property
    def technologies(self) -> frozenset[int]:
        """Give the numbers of all technologies, also those that happen by themselves."""
        return frozenset(number for what, number in self.ways if what == "known")

    @property
    def age(self) -> int:
        """Give the last age that he can reach, from 0."""
        return max((n for n, age in enumerate(self.tree.ages) if age.technology in self.technologies), default=0)

    def names(self) -> dict[str, tuple[str, ...]]:
        """Give what a player would call it, by group. A building that is off and only stands is not in it."""
        found: dict[str, dict[str, None]] = {group: {} for group in GROUPS}
        for number, thing in self.tree.things.items():
            way = self.ways.get(Node("have", number))
            if way and is_shown(self.tree, number) and not (way.how == STANDING and number in self._closed):
                found[thing.group][thing.called] = None
        for number, technology in self.tree.technologies.items():
            if number in self.technologies and technology.name:
                found[TECHNOLOGY][technology.name] = None
        return {group: tuple(names) for group, names in found.items()}

    @cached_property
    def _closed(self) -> frozenset[int]:
        center = {self.tree.center} if self.tree.foundation in self.off.things else set[int]()
        return self.off.things | center


def is_shown(tree: Tree, number: int) -> bool:
    """Say whether a player sees this. All that has a name counts, however he comes to it."""
    return number != tree.builder and bool(tree.things[number].called)


class Player:
    """One player before the match. It answers what he can reach with different things switched off."""

    def __init__(self, tree: Tree, game: Game | None = None, start: Start | None = None) -> None:
        self.tree: Tree = tree
        self.start: Start = start or Start()
        self.rules: Rules = Rules(tree, game or Game())
        self._found: dict[Off, Reach] = {}
        self._given: list[Rule] = list(self._starts())
        self._listed: list[Rule] = []
        self._waiting: dict[Node, list[int]] = {}
        self._list([*self.rules.rules, *self._first_center()])
        self._switch_off_late()
        if self.start.finished:
            self._finish()

    @property
    def every_rule(self) -> list[Rule]:
        """Give all rules, with those of the start."""
        return self._given + self._listed

    @cached_property
    def _by_what_they_give(self) -> dict[Node, list[Rule]]:
        found: dict[Node, list[Rule]] = {}
        for rule in self.every_rule:
            found.setdefault(rule.gives, []).append(rule)
        return found

    def ways_to(self, node: Node) -> list[Rule]:
        """Give all rules that bring this."""
        return self._by_what_they_give.get(node, [])

    def _starts(self) -> Iterator[Rule]:
        tree, start = self.tree, self.start
        standing = start.standing if start.standing is not None else (tree.center, tree.villagers[0])
        for number in standing:
            yield Rule(Node("have", number), (), STANDING)
        known = [age.technology for age in tree.ages[: start.age + 1]]
        for number in (*known, tree.ages[start.age].started, *start.known):
            if number >= 0:
                yield Rule(Node("known", number), (), STANDING)

    def _first_center(self) -> Iterator[Rule]:
        """Villagers without a town center can found one."""
        tree, rules = self.tree, self.rules
        centers = {rules.stand(tree.center), rules.stand(tree.foundation)}
        if self.start.first_center and not centers & {rules.stand(each.gives.number) for each in self._given}:
            cost, seconds = rules.prices.of_thing(tree.foundation, tree.things[tree.foundation])
            needs = (rules.stand(tree.builder),)
            yield Rule(Node("have", tree.foundation), needs, FIRST_CENTER, (), 0, cost, seconds, tree.builder)

    def _list(self, rules: Iterable[Rule]) -> None:
        self._listed = list(rules)
        self._waiting = {}
        for index, rule in enumerate(self._listed):
            for node in {*rule.needs, *rule.some}:
                self._waiting.setdefault(node, []).append(index)
        self._found.clear()

    def _switch_off_late(self) -> None:
        """Take out what an automatic technology switches off before a player could have researched it.

        He could not when each way to it leads through what the automatic one needs.
        """
        possible = self.reach().technologies
        lost: set[int] = set()
        for number in possible - self.rules.at_start:
            technology = self.rules.technologies[number]
            victims = {int(c.d) for c in technology.does if c.kind == FORBID and c.d >= 0} & possible
            if victims and self.rules.by_itself(number):
                lost |= victims - self.reach(Off(technologies=frozenset(technology.needs))).technologies
        lost -= self.rules.kept
        if lost:
            self._list(e for e in self._listed if not (e.gives.what == "known" and e.gives.number in lost))

    def _finish(self) -> None:
        everything = [Rule(Node("have", number), (), STANDING) for number in self._makers()]
        given, self._given = self._given, self._given + everything
        self._found.clear()
        done = self.reach().technologies
        self._given = given + [Rule(Node("known", number), (), STANDING) for number in sorted(done)]
        self._found.clear()

    def _makers(self) -> set[int]:
        return {rule.place for rule in self._listed if rule.place in self.tree.things}

    def reach(self, off: Off = NOTHING_OFF) -> Reach:
        """Find all that he can come to have while these are off."""
        if off not in self._found:
            self._found[off] = Reach(self.tree, self._walk(off), off)
        return self._found[off]

    def _walk(self, off: Off) -> dict[Node, Rule]:
        found: dict[Node, Rule] = {}
        # What happens by itself goes before what a player chooses.
        at_once, chosen = deque(self._given), deque[Rule]()
        needs = [len(set(rule.needs)) for rule in self._listed]
        some = [rule.enough if rule.some else 0 for rule in self._listed]

        def open_up(index: int) -> None:
            rule = self._listed[index]
            if not needs[index] and some[index] <= 0 and rule.gives not in found and not off.closes(rule):
                (at_once if rule.how in (BY_ITSELF, WITH_ANOTHER) else chosen).append(rule)

        for index in range(len(self._listed)):
            open_up(index)
        while at_once or chosen:
            rule = (at_once or chosen).popleft()
            if rule.gives in found:
                continue
            found[rule.gives] = rule
            for index in self._waiting.get(rule.gives, ()):
                if rule.gives in self._listed[index].needs:
                    needs[index] -= 1
                else:
                    some[index] -= 1
                open_up(index)
        return found
