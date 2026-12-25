"""Finds the smallest thing to switch off so that a player cannot have something, and what falls with it."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from techtree.limits import later, refused
from techtree.rules import Node
from techtree.switches import Switch, getting, of_player, together
from techtree.tree import GROUPS
from techtree.walk import Off, Player

MOST = 3  # Larger cuts are not looked for.


@dataclass(frozen=True)
class Cut:
    """Switches that together forbid the targets, and what else a player loses by them."""

    switches: tuple[Switch, ...]
    falls: dict[str, tuple[str, ...]]  # By group, without the targets and the switches.
    more: int = 0  # How many of the switches are not targets.

    @property
    def size(self) -> int:
        """Say how much else falls."""
        return self.more + sum(len(names) for names in self.falls.values())

    @property
    def off(self) -> Off:
        """Give the numbers to switch off."""
        return together(self.switches)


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


def never(player: Player, targets: Iterable[Switch]) -> list[Switch]:
    """Give the targets that he cannot come to have, with nothing off."""
    return [each for each in targets if not getting(player, each, Off())]


def forbid(player: Player, targets: Sequence[Switch], most: int = MOST) -> list[Cut]:
    """Find the ways to forbid all targets. The first one takes the least else, and then the fewest switches.

    It gives every single switch that is enough, and pairs when less falls with them. Without any, it looks for three.
    A unit comes with its later forms, and what `check` would refuse is left out.
    What he starts with stays, and only getting another one is forbidden. An empty list means that no small cut exists,
    or that he can come to have none of the targets: see `never`.
    """
    wanted = [each for each in targets if getting(player, each, Off())]
    if not wanted:
        return []
    everything = of_player(player)
    enough = [(each,) for each in everything if not _open(player, wanted, each.off)]
    cuts = _cuts(player, enough, wanted)
    for size in range(2, most + 1):
        best = min((cut.size for cut in cuts), default=-1)
        if best == 0 or (cuts and size > 2):  # noqa: PLR2004 three are only for what nothing smaller forbids
            break
        larger = [many for many in _larger(player, everything, wanted, size) if len(many) == size]
        cuts += [cut for cut in _cuts(player, larger, wanted) if best < 0 or cut.size < best]
    return sorted(cuts, key=lambda cut: (cut.size, len(cut.switches), [each.name for each in cut.switches]))


def _cuts(player: Player, options: Iterable[tuple[Switch, ...]], targets: Sequence[Switch]) -> list[Cut]:
    """Give the options that hold, each once, with the later forms of their units."""
    whole = {frozenset(e.name for e in many): many for many in (_with_later(player, option) for option in options)}
    named = {each.name for each in targets}
    return [
        Cut(many, falls(player, together(many), (*many, *targets)), len({each.name for each in many} - named))
        for many in whole.values()
        if not refused(player, many, targets)
    ]


def _with_later(player: Player, many: tuple[Switch, ...]) -> tuple[Switch, ...]:
    """Add what the units become by upgrades, as far as he can still have it."""
    things = player.reach(together(many)).things & {n for each in many for n in later(player, each)}
    return (*many, *(each for each in of_player(player) if each.off.things & things and each not in many))


def _open(player: Player, targets: Iterable[Switch], off: Off) -> list[Switch]:
    return [target for target in targets if getting(player, target, off)]


def _steps(player: Player, wanted: Switch, what: str, off: Off) -> set[int]:
    """Give the numbers on the way that the walk found to the wanted ones."""
    ways = player.reach(off).ways
    waiting = [node for rule in getting(player, wanted, off) for node in (rule.gives, *rule.needs, *rule.some)]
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
    first = still[0]
    things, known = _steps(player, first, "have", closed), _steps(player, first, "known", closed)
    steps = [each for each in options if each.off.things & things or each.off.technologies & known]
    return [found for each in steps for found in _larger(player, options, targets, size, (*off, each))]
