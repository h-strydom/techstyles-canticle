"""Checks a list of things that a scenario switches off, before somebody builds it."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from functools import lru_cache

from techtree.rules import ENABLE, STANDING, UPGRADED, WITH_ANOTHER, Rule
from techtree.switches import Switch, getting, has, made_at, of_player, together
from techtree.tree import BUILDING, UNIT
from techtree.unread import unread
from techtree.walk import Off, Player, is_shown
from techtree.words import joined, label, told

TWIGS = 2  # From this many kinds of units of one building on, we ask for the building.


@dataclass(frozen=True)
class Problem:
    """Something about the limits. A build stops at a refused one. The others are good to know."""

    kind: str  # "twigs", "open", "nothing", "stands" or "unknown".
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
        *refused(player, off, forbidden, meant),
        *_nothing(player, off),
        *_standing(player, off),
        *_without_button(player, off),
        *(Problem("unknown", text, refused=False) for text in unread(player, together(off))),
    ]


def refused(
    player: Player, off: Sequence[Switch], forbidden: Sequence[Switch] = (), meant: Sequence[Switch] = ()
) -> list[Problem]:
    """Give only the problems that a build stops at. `forbid` names nothing that has one."""
    return [*_twigs(player, off, meant), *_open(player, off, forbidden), *_later_forms(player, off)]


def later(player: Player, one: Switch) -> frozenset[int]:
    """Give the things that a switch becomes by upgrades, in all steps."""
    return frozenset(_later(_upgrades(player), one.off.things))


@lru_cache(maxsize=256)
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
        cut = [each for each in kinds if each.off.things & closed.things]
        left = [each.name for each in kinds if each not in cut and has(player, each, closed)]
        if len(cut) < max(TWIGS, len(left)):
            continue
        rest = f"still makes {joined(left)}" if left else "is not off"
        text = f"{joined(each.name for each in cut)} are off one by one, and the {place.name} {rest}."
        yield Problem("twigs", f"{text} Switch off the {place.name}, or say that you mean it.", refused=True)


def _open(player: Player, off: Sequence[Switch], forbidden: Sequence[Switch]) -> Iterator[Problem]:
    closed = together(off)
    for each in {one.name: one for one in (*off, *forbidden)}.values():
        ways = getting(player, each, closed)
        if each.group == BUILDING:  # Its later forms and its parts say nothing more.
            ways = [way for way in ways if way.how not in (UPGRADED, WITH_ANOTHER)] or ways
        still = {told(player.tree, way) for way in ways}
        if still:
            yield Problem("open", f"He can still have {each.name}: {joined(sorted(still))}.", refused=True)


def _later_forms(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    closed = together(off)
    things = player.reach(closed).things
    after = _upgrades(player)
    for each in off:
        later = _later(after, each.off.things) & things - closed.things
        names = {n: player.tree.things[n].called for n in sorted(later) if is_shown(player.tree, n)}
        if names:
            forms = [name if name not in each.name else f"{name} (thing:{n})" for n, name in names.items()]
            text = f"{each.name} is off, but not what it becomes: {joined(forms)}. The game may still give that."
            yield Problem("open", text, refused=True)


def _nothing(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    whole = player.reach(together(off))
    for each in off:
        if not has(player, each, Off()):
            yield Problem("nothing", f"{each.name} changes nothing: {why_never(player, each)}.", refused=False)
            continue
        others = [one for one in off if one is not each]
        rest = together(others)
        if has(player, each, rest) or player.reach(rest).names() != whole.names():
            continue
        by = [one.name for one in others if not has(player, each, one.off)]
        reason = f"it falls with the {by[0]}" if by else "it falls with the others together"
        yield Problem("nothing", f"{each.name} changes nothing: {reason}.", refused=False)


def _without_button(player: Player, off: Sequence[Switch]) -> Iterator[Problem]:
    closed, hidden = together(off).things, player.rules.without_button
    for technology in player.rules.technologies.values():
        brought = {command.a for command in technology.does if command.kind == ENABLE}
        for number in sorted(brought & hidden - closed) if brought & closed else ():
            name = player.tree.things[number].called
            text = f"{name} stays on, and no menu has a button for it. So he should not be able to make it."
            yield Problem("stands", text, refused=False)


def why_never(player: Player, each: Switch) -> str:
    """Say why a player can never have something, with nothing off."""
    game = player.rules.game
    who = f"the {game.people}" if game.people else "those who lack nothing"
    if has(player, each, Off()):
        return f"{who} start with it, and cannot get another"
    if has(Player(player.tree, game), each, Off()):
        return f"{who} cannot have it from this start"
    return f"{who} never have it"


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
