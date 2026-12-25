"""Names what a scenario can switch off, and turns a name into the numbers that the game needs."""

from collections.abc import Collection, Iterable, Iterator
from dataclasses import dataclass, replace
from functools import lru_cache

from techtree.rules import MADE, STANDING, UPGRADED, WITH_ANOTHER, Node, Rule
from techtree.tree import BUILDING, TECHNOLOGY, UNIT, Tree, UnknownNameError
from techtree.walk import Off, Player, is_shown


@dataclass(frozen=True)
class Switch:
    """All that has one name: a building in the form of every age, or a unit with the technology that brings it.

    `also` are units with this name that nobody makes: others turn into them, or they are given. Switching them off
    changes nothing, and who gets one has the thing.
    """

    name: str
    group: str
    off: Off
    also: frozenset[int] = frozenset()

    @property
    def things(self) -> frozenset[int]:
        """Give all things that count as this."""
        return self.off.things | self.also


def switches(tree: Tree) -> dict[str, Switch]:
    """Give all switches of a game by their name in small letters."""
    found: dict[str, Switch] = {}

    def add(name: str, group: str, off: Off, also: Collection[int] = ()) -> None:
        old = found.get(name.casefold(), Switch(name, group, Off()))
        found[name.casefold()] = replace(old, off=old.off | off, also=old.also | set(also))

    for number, thing in tree.things.items():
        if not is_shown(tree, number) or number == tree.center:
            continue
        if any(place.thing >= 0 for place in thing.places) or number in tree.villagers:
            add(thing.called, thing.group, Off(things=frozenset({number})))
        elif thing.group == UNIT:
            add(thing.called, thing.group, Off(), {number})
    for number, technology in tree.technologies.items():
        if technology.name:
            add(technology.name, TECHNOLOGY, Off(technologies=frozenset({number})))
    return found


def switch(tree: Tree, text: str) -> Switch:
    """Find a switch by its name, or by a number such as `thing:87` and `technology:100`.

    Raises:
        UnknownNameError: there is no such name or number.
    """
    found = switches(tree)
    if text.casefold() in found:
        return found[text.casefold()]
    what, _, digits = text.partition(":")
    if digits.isdecimal():
        number = int(digits)
        if what == "thing" and number in tree.things:
            thing = tree.things[number]
            return Switch(f"{thing.name or thing.inside} ({text})", thing.group, Off(things=frozenset({number})))
        if what == "technology" and number in tree.technologies:
            technology = tree.technologies[number]
            name = f"{technology.name or technology.inside} ({text})"
            return Switch(name, TECHNOLOGY, Off(technologies=frozenset({number})))
    near = [each.name for name, each in found.items() if text.casefold() in name]
    raise UnknownNameError(f"{tree.game} has nothing called {text}. Near: {', '.join(near[:8]) or 'nothing'}.")


def together(many: Iterable[Switch]) -> Off:
    """Join the numbers of switches."""
    whole = Off()
    for each in many:
        whole |= each.off
    return whole


def by_numbers(tree: Tree, off: Off) -> list[Switch]:
    """Give the switches of numbers from a scenario, each with only the numbers that stand there."""
    found: list[Switch] = []
    left = off
    for each in switches(tree).values():
        part = Off(each.off.things & off.things, each.off.technologies & off.technologies)
        if part != Off():
            found.append(replace(each, off=part))
            left -= part
    known = Off(left.things & set(tree.things), left.technologies & set(tree.technologies))
    found += [switch(tree, f"thing:{number}") for number in sorted(known.things)]
    return found + [switch(tree, f"technology:{number}") for number in sorted(known.technologies)]


def has(player: Player, one: Switch, off: Off) -> bool:
    """Say whether a player can still have something of a switch, while these are off."""
    reach = player.reach(off)
    return bool(one.things & reach.things or one.off.technologies & reach.technologies)


def getting(player: Player, one: Switch, off: Off) -> list[Rule]:
    """Give the ways in which a player can still come to have something of a switch, while these are off.

    What is there from the start is not one of them, nor are the later forms and the parts of a building that stands.
    """
    nodes = [Node("have", n) for n in sorted(one.things)] + [Node("known", n) for n in sorted(one.off.technologies)]
    return [rule for node in nodes for rule in _new(player, node, off, set())]


def _new(player: Player, node: Node, off: Off, seen: set[Node]) -> Iterator[Rule]:
    ways = player.reach(off).ways
    seen.add(node)
    if node not in ways or (node.what == "known" and ways[node].how == STANDING):
        return
    for rule in player.ways_to(node):
        there = sum(each in ways for each in rule.some) >= rule.enough and all(each in ways for each in rule.needs)
        if not there or rule.how == STANDING or off.closes(rule):
            continue
        building = node.what == "have" and player.tree.things[node.number].group == BUILDING
        if rule.how == WITH_ANOTHER or (rule.how == UPGRADED and building):
            old = next(each for each in rule.needs if each.what == "have")
            if old in seen or not any(_new(player, old, off, seen)):
                continue
        yield rule


@lru_cache(maxsize=16)
def of_player(player: Player) -> list[Switch]:
    """Give the switches of all that a player could have with nothing off."""
    return [each for each in switches(player.tree).values() if has(player, each, Off())]


@lru_cache(maxsize=2048)
def made_at(player: Player, place: Switch) -> list[Switch]:
    """Give all that a player could make or research at a building, without the steps to a later age."""
    stands = {player.rules.stand(number).number for number in place.off.things}
    ages = {age.technology for age in player.tree.ages}
    whole = player.reach()
    things: set[int] = set()
    technologies: set[int] = set()
    for rule in player.every_rule:
        if rule.place in player.tree.things and player.rules.stand(rule.place).number in stands:
            what, number = rule.gives
            if what == "have" and rule.how == MADE and number in whole.things and is_shown(player.tree, number):
                things.add(number)
            elif what == "known" and number in whole.technologies - ages:
                technologies.add(number)
    return [e for e in switches(player.tree).values() if e.off.things & things or e.off.technologies & technologies]
