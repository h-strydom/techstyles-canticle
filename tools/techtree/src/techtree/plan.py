"""Finds a cheap way from a start to something, with its cost and time."""

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from heapq import heappop, heappush

from techtree.prices import Prices
from techtree.rules import FREE, UPGRADED, Node, Rule
from techtree.switches import Switch
from techtree.tree import Cost
from techtree.walk import Off, Player


@dataclass(frozen=True)
class Step:
    """One thing to make or research. Times are in game seconds, from the start."""

    rule: Rule
    cost: Cost
    begins: int
    ends: int


@dataclass(frozen=True)
class Plan:
    """The steps in an order that works."""

    steps: tuple[Step, ...]

    @property
    def cost(self) -> Cost:
        """Add up all costs."""
        whole: Cost = {}
        for step in self.steps:
            for kind, amount in step.cost.items():
                whole[kind] = whole.get(kind, 0) + amount
        return dict(sorted(whole.items()))

    @property
    def seconds(self) -> int:
        """Give the earliest end: one villager on each building, each building does one thing at a time."""
        return max((step.ends for step in self.steps), default=0)


type _Weight = Callable[[Rule], float]
type _Ways = dict[Node, tuple[Rule, tuple[Node, ...]]]  # Each with the parts that it was chosen with.


def plan(player: Player, targets: Collection[Node], off: Off | None = None) -> Plan | None:
    """Find a cheap way to one of each target. None when there is no way.

    It adds up all resources as if they were worth the same, and seconds count only between equal costs. It looks for
    the cheapest way step by step and then tries to do without each step. So it is a good way, not always the best.
    """
    closed = off or Off()
    search = _Search([rule for rule in player.every_rule if not closed.closes(rule)])
    best = search.cheapest(targets, set(), set())
    if best is None:
        return None
    better = True
    while better:
        better = False
        for step in [rule for rule in best if rule.cost]:
            other = search.cheapest(targets, {rule.gives for rule in best if rule is not step}, {step.gives})
            if other and _worth(other) < _worth(best):
                best, better = other, True
                break
    return _timed(player, best)


def plan_for(player: Player, wanted: Sequence[Switch], off: Off | None = None) -> Plan | None:
    """Find a cheap way to one of each switch, in whichever form costs the least. None when one is out of reach."""
    reach = player.reach(off or Off())
    nodes: list[Node] = []
    for each in wanted:
        found = [Node("have", n) for n in sorted(each.off.things & reach.things)]
        found = found or [Node("known", n) for n in sorted(each.off.technologies & reach.technologies)]
        ways = [(node, way) for node in found if (way := plan(player, [node], off))]
        if not ways:
            return None
        nodes.append(min(ways, key=lambda way: (sum(way[1].cost.values()), way[1].seconds))[0])
    return plan(player, nodes, off)


def _weight(rule: Rule) -> float:
    # To make a thing is better than to make an older one that is upgraded.
    return sum(rule.cost.values()) + rule.seconds / 1000 + (0.1 if rule.how == UPGRADED else 0)


def _worth(rules: Collection[Rule]) -> float:
    return sum(map(_weight, rules))


class _Search:
    """Settles one thing after the other, the cheapest first, as in Knuth's generalization of Dijkstra's algorithm."""

    def __init__(self, rules: list[Rule]) -> None:
        self.rules: list[Rule] = rules
        self.waiting: dict[Node, list[int]] = {}
        for index, rule in enumerate(rules):
            for node in {*rule.needs, *rule.some}:
                self.waiting.setdefault(node, []).append(index)

    def cheapest(
        self, targets: Collection[Node], liked: Collection[Node], banned: Collection[Node]
    ) -> list[Rule] | None:
        """Solve it once. Steps that are liked count nothing, because another part of the way has them already."""
        price: dict[Node, float] = {}
        ways: _Ways = {}
        parts: list[list[Node]] = [[] for _ in self.rules]
        missing = [len(set(rule.needs)) + (max(rule.enough, 0) if rule.some else 0) for rule in self.rules]
        ready: list[tuple[float, int]] = []

        def open_up(index: int) -> None:
            rule = self.rules[index]
            if rule.gives not in price and rule.gives not in banned:
                own = 0.0 if rule.gives in liked else _weight(rule)
                heappush(ready, (own + sum(price[node] for node in parts[index]), index))

        for index, count in enumerate(missing):
            if not count:
                open_up(index)
        left = set(targets)
        while ready and left:
            whole, index = heappop(ready)
            node = self.rules[index].gives
            if node in price:
                continue
            price[node], ways[node] = whole, (self.rules[index], tuple(parts[index]))
            left.discard(node)
            for other in self.waiting.get(node, ()):
                # The cheapest come first, so later ones of `some` are not needed when there are enough.
                if missing[other] and self._counts(other, node, parts[other]):
                    parts[other].append(node)
                    missing[other] -= 1
                    if not missing[other]:
                        open_up(other)
        return None if left else _in_order(ways, targets)

    def _counts(self, index: int, node: Node, parts: list[Node]) -> bool:
        """Say whether a rule still needs this one. Enough of those that it can choose from may be there already."""
        rule = self.rules[index]
        return node in rule.needs or sum(each in rule.some for each in parts) < rule.enough


def _in_order(ways: _Ways, targets: Collection[Node]) -> list[Rule]:
    done: dict[Node, None] = {}

    def visit(node: Node) -> None:
        if node in done:
            return
        for each in ways[node][1]:
            visit(each)
        done[node] = None

    for target in targets:
        visit(target)
    return [ways[node][0] for node in done]


def _timed(player: Player, rules: list[Rule]) -> Plan:
    """Say when each step begins and ends, and what it costs after the bonuses that the steps before it brought."""
    prices: Prices = player.rules.prices.copy()
    ready: dict[Node, int] = {}
    busy: dict[int, int] = {}
    steps: list[Step] = []
    tree = player.tree
    for rule in rules:
        what, number = rule.gives
        cost, seconds = rule.cost, rule.seconds
        if rule.place in tree.things:
            if what == "known":
                cost, seconds = prices.of_technology(number, player.rules.technologies[number], rule.place)
            else:
                cost, seconds = prices.of_thing(number, player.rules.things[number], rule.place)
        begins = max((ready[node] for node in (*rule.needs, *rule.some) if node in ready), default=0)
        works = rule.place in tree.things and rule.place != tree.builder
        if works:
            begins = max(begins, busy.get(rule.place, 0))
        ends = begins + seconds
        ready[rule.gives] = ends
        if works:
            busy[rule.place] = ends
        if what == "known":
            prices.apply(player.rules.technologies[number].does)
        if cost or seconds or rule.how == FREE:
            steps.append(Step(rule, cost, begins, ends))
    return Plan(tuple(steps))
