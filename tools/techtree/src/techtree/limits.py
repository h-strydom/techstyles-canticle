"""Checks a list of things that a scenario switches off, before somebody builds it."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from techtree.rules import STANDING, UPGRADED, WITH_ANOTHER, Game, Node, Rule
from techtree.switches import Switch, has, made_at, of_player
from techtree.tree import BUILDING, UNIT
from techtree.trunks import together
from techtree.walk import Off, Player, is_shown
from techtree.words import joined, label, told

TWIGS = 2  # From this many kinds of units of one building on, we ask for the building.


@dataclass(frozen=True)
class Problem:
    """Something about the limits. A build stops at a refused one. The others are good to know."""

    kind: str  # "twigs", "open", "nothing" or "stands".
    text: str
    refused: bool


def check(
    player: Player, off: Sequence[Switch], forbidden: Sequence[Switch] = (), meant: Sequence[Switch] = ()
) -> list[Problem]:
    """Look for twigs, for ways that stay open, and for limits that change nothing.

    Args:
        player: who gets the limits, from his start.
        off: what the scenario switches off.
        forbidden: what he must not be able to have. What is off counts as forbidden too.
        meant: buildings of which only single things are off, because the author wants it so.
    """
    return [
        *_twigs(player, off, meant),
        *_open(player, off, forbidden),
        *_later_forms(player, off),
        *_nothing(player, off),
        *_standing(player, off),
    ]


def _upgrades(player: Player) -> dict[int, set[int]]:
    """Give for each thing what it can become by an upgrade."""
    after: dict[int, set[int]] = {}
    for rule in player.every_rule:
        old = [node.number for node in rule.needs if node.what == "may"]
        if rule.gives.what == "may" and old:
            after.setdefault(old[0], set()).add(rule.gives.number)
    return after


def _later(after: dict[int, set[int]], things: frozenset[int]) -> set[int]:
    found: set[int] = set()
    waiting = list(things)
    while waiting:
        fresh = after.get(waiting.pop(), set()) - found
        found |= fresh
        waiting += fresh
    return found


def _twigs(player: Player, off: Sequence[Switch], meant: Sequence[Switch]) -> Iterator[Problem]:
    closed = together(off)
    after = _upgrades(player)
    names, kept = {each.name for each in off}, {each.name for each in meant}
    for place in of_player(player):
        if place.group != BUILDING or place.name in names | kept:
            continue
        units = [each for each in made_at(player, place) if each.group == UNIT]
        better = {n for each in units for n in _later(after, each.off.things)}
        kinds = [each for each in units if not each.off.things & better]  # The first form of each line.
        cut = [each for each in kinds if (each.off.things | _later(after, each.off.things)) & closed.things]
        left = [each.name for each in kinds if each not in cut and has(player, each, closed)]
        if len(cut) < max(TWIGS, len(left)):
            continue
        rest = f"still makes {joined(left)}" if left else "is not off"
        text = f"{joined(each.name for each in cut)} are off one by one, and the {place.name} {rest}."
        yield Problem("twigs", f"{text} Switch off the {place.name}, or say that you mean it.", refused=True)


def _open(player: Player, off: Sequence[Switch], forbidden: Sequence[Switch]) -> Iterator[Problem]:
    ways = player.reach(together(off)).ways
    for each in {one.name: one for one in (*off, *forbidden)}.values():
        nodes = [Node("have", n) for n in each.off.things] + [Node("known", n) for n in each.off.technologies]
        still = {told(player.tree, ways[node]) for node in nodes if node in ways and not _stood(ways, node)}
        if still:
            yield Problem("open", f"He can still have {each.name}: {joined(sorted(still))}.", refused=True)


def _stood(ways: dict[Node, Rule], node: Node) -> bool:
    """Say whether something is there from the start, or comes from something that is."""
    while ways[node].how in (UPGRADED, WITH_ANOTHER):
        node = next(each for each in ways[node].needs if each.what == "have")
    return ways[node].how == STANDING


def _later_forms(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    closed = together(off)
    things = player.reach(closed).things
    after = _upgrades(player)
    for each in off:
        later = _later(after, each.off.things) & things - closed.things
        names = {n: player.tree.things[n].name for n in sorted(later) if is_shown(player.tree, n)}
        if names:
            forms = [name if name not in each.name else f"{name} (thing:{n})" for n, name in names.items()]
            text = f"{each.name} is off, but not what it becomes: {joined(forms)}. The game may still give that."
            yield Problem("open", text, refused=True)


def _nothing(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    whole = player.reach(together(off))
    for each in off:
        if not has(player, each, Off()):
            yield Problem("nothing", f"{each.name} changes nothing: {_why_never(player, each)}.", refused=False)
            continue
        others = [one for one in off if one is not each]
        rest = together(others)
        if has(player, each, rest) or player.reach(rest).names() != whole.names():
            continue
        by = [one.name for one in others if not has(player, each, one.off)]
        reason = f"it falls with the {by[0]}" if by else "it falls with the others together"
        yield Problem("nothing", f"{each.name} changes nothing: {reason}.", refused=False)


def _why_never(player: Player, each: Switch) -> str:
    game = player.rules.game
    anybody = Player(player.tree, Game("", game.allies, game.mode), player.start)
    if has(anybody, each, Off()):
        return f"the {game.people} never have it"
    return "nobody can have it from this start"


def _standing(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    given: list[Rule] = [rule for rule in player.every_rule if rule.how == STANDING]
    closed = together(off)
    center = player.tree.foundation in closed.things
    for rule in given:
        what, number = rule.gives
        name = label(player.tree, rule.gives)
        if what == "have" and (number in closed.things or (center and number == player.tree.center)):
            text = f"{name} is off, and one stands. It should go on working. The game has not shown that yet."
            yield Problem("stands", text, refused=False)
        elif what == "known" and number in closed.technologies:
            yield Problem("stands", f"{name} is off, and he starts with it.", refused=False)
