"""Names what a scenario can switch off, and turns a name into the numbers that the game needs."""

from dataclasses import dataclass

from techtree.rules import MADE
from techtree.tree import TECHNOLOGY, Tree, UnknownNameError
from techtree.walk import Off, Player, is_shown


@dataclass(frozen=True)
class Switch:
    """All that has one name: a building in the form of every age, or a unit with the technology that brings it."""

    name: str
    group: str
    off: Off


def switches(tree: Tree) -> dict[str, Switch]:
    """Give all switches of a game by their name in small letters."""
    found: dict[str, Switch] = {}

    def add(name: str, group: str, off: Off) -> None:
        key = name.casefold()
        old = found.get(key)
        found[key] = Switch(old.name, old.group, old.off | off) if old else Switch(name, group, off)

    for number, thing in tree.things.items():
        if is_shown(tree, number) and number != tree.center:
            add(thing.name, thing.group, Off(things=frozenset({number})))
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


def by_numbers(tree: Tree, off: Off) -> list[Switch]:
    """Give the switches of numbers from a scenario, each with only the numbers that stand there."""
    found: list[Switch] = []
    left = off
    for each in switches(tree).values():
        part = Off(each.off.things & off.things, each.off.technologies & off.technologies)
        if part != Off():
            found.append(Switch(each.name, each.group, part))
            left -= part
    known = Off(left.things & set(tree.things), left.technologies & set(tree.technologies))
    found += [switch(tree, f"thing:{number}") for number in sorted(known.things)]
    return found + [switch(tree, f"technology:{number}") for number in sorted(known.technologies)]


def has(player: Player, one: Switch, off: Off) -> bool:
    """Say whether a player can still have something of a switch, while these are off."""
    reach = player.reach(off)
    return bool(one.off.things & reach.things or one.off.technologies & reach.technologies)


def of_player(player: Player) -> list[Switch]:
    """Give the switches of all that a player could have with nothing off."""
    return [each for each in switches(player.tree).values() if has(player, each, Off())]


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
