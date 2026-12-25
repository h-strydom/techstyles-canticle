"""Finds the smallest thing to switch off so that a player cannot have something, and what falls with it."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from techtree.rules import Node
from techtree.switches import Switch, has, of_player
from techtree.tree import GROUPS
from techtree.walk import Off, Player

MOST = 3  # Larger cuts are not looked for.


@dataclass(frozen=True)
class Cut:
    """Switches that together forbid the targets, and what else a player loses by them."""

    switches: tuple[Switch, ...]
    falls: dict[str, tuple[str, ...]]  # By group, without the targets and the switches.

    @property
    def size(self) -> int:
        """Say how much else falls."""
        return sum(len(names) for names in self.falls.values())

    @property
    def off(self) -> Off:
        """Give the numbers to switch off."""
        return together(self.switches)


def together(many: Iterable[Switch]) -> Off:
    """Join the numbers of switches."""
    whole = Off()
    for each in many:
        whole |= each.off
    return whole


def falls(
    player: Player, off: Off, without: Iterable[Switch] = (), before: Off | None = None
) -> dict[str, tuple[str, ...]]:
    """Give by group what a player loses when these are off, against what was off `before`."""
    named = {each.name for each in without}
    had, has_now = player.reach(before or Off()).names(), player.reach(off).names()
    return {
        group: tuple(name for name in had[group] if name not in has_now[group] and name not in named)
        for group in GROUPS
    }


def forbid(player: Player, targets: Sequence[Switch], most: int = MOST) -> list[Cut]:
    """Find the ways to forbid all targets. The first one takes the fewest switches, and then the least else.

    It gives every single switch that is enough, and pairs when less falls with them. Without any, it looks for three.
    An empty list means that no small cut exists, such as for something that stands from the start.
    """
    everything = of_player(player)
    enough = [each for each in everything if not _open(player, targets, each.off)]
    cuts = [_cut(player, (each,), targets) for each in enough]
    best = min((cut.size for cut in cuts), default=-1)
    for size in range(2, most + 1):
        if best == 0 or (cuts and size > 2):  # noqa: PLR2004 three are only for what nothing smaller forbids
            break
        found = {frozenset(e.name for e in many): many for many in _larger(player, everything, targets, size)}
        larger = [_cut(player, many, targets) for many in found.values() if len(many) == size]
        cuts += [cut for cut in larger if best < 0 or cut.size < best]
    return sorted(cuts, key=lambda cut: (len(cut.switches), cut.size, [each.name for each in cut.switches]))


def _cut(player: Player, many: tuple[Switch, ...], targets: Sequence[Switch]) -> Cut:
    return Cut(many, falls(player, together(many), (*many, *targets)))


def _open(player: Player, targets: Iterable[Switch], off: Off) -> list[Switch]:
    return [target for target in targets if has(player, target, off)]


def _steps(player: Player, wanted: Off, what: str = "have", off: Off | None = None) -> set[int]:
    """Give the numbers on the way that the walk found to the wanted ones."""
    ways = player.reach(off or Off()).ways
    waiting = [Node("have", n) for n in wanted.things] + [Node("known", n) for n in wanted.technologies]
    passed: set[Node] = set()
    while waiting:
        node = waiting.pop()
        if node in passed or node not in ways:
            continue
        passed.add(node)
        rule = ways[node]
        waiting += [*rule.needs, *(each for each in rule.some if each in ways)]
    return {number for kind, number in passed if kind == what}


def _larger(
    player: Player, options: Sequence[Switch], targets: Sequence[Switch], size: int, off: tuple[Switch, ...] = ()
) -> list[tuple[Switch, ...]]:
    """Cut the way that is still open, at each of its steps in turn, until none is left."""
    closed = together(off)
    still = _open(player, targets, closed)
    if not still:
        return [off]
    if len(off) == size:
        return []
    first = together(still[:1])
    things, known = _steps(player, first, "have", closed), _steps(player, first, "known", closed)
    steps = [each for each in options if each.off.things & things or each.off.technologies & known]
    return [found for each in steps for found in _larger(player, options, targets, size, (*off, each))]
