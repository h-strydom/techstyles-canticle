"""Says what the tool does not understand in the data, so that nobody takes its answers for more than they are.

Most commands of an effect change how strong, fast or cheap something is. They cannot bring a thing or take it away, and
all numbers that we have looked at stand here. Each other number gets a sentence.
"""

from collections.abc import Iterator

from techtree.prices import ALLIED, CHANGE_TECHNOLOGY, TECHNOLOGY_COST, TECHNOLOGY_TIME
from techtree.rules import (
    ADD_PLACE,
    CENTERS,
    CHANGE_RESOURCE,
    ENABLE,
    FORBID,
    PLACE,
    PLACE_OF_TECHNOLOGY,
    SET,
    SPAWN,
    STATE_OF_TECHNOLOGY,
    UPGRADE,
    WHICH_PLACE,
)
from techtree.tree import FOOD, GOLD, STONE, WOOD, Command, Cost
from techtree.walk import Off, Player

PLUS, TIMES, TIMES_RESOURCE = 4, 5, 6
OTHERS = range(20, 50)  # The same commands for enemies, for neutral players and for nature.
# The same commands for the one building where a technology is researched. The last one also multiplies.
ONE_BUILDING = {200: SET, 201: PLUS, 202: TIMES, 204: PLUS}
FUNCTION = 33  # Setting this resource runs a function of the game's own file Effects.xs, with that number.
# We have read these in that file. They change prices, times, strength and what units do. The first one, which is not
# here, also gives a llama.
FUNCTIONS = {*range(2, 17), *range(25, 33), *range(34, 37), 38, 39, *range(50, 57), *range(1000, 1005)}
RESOURCES = {
    *(0, 1, 2, 3, 4, 6, 32, 36, 46, 47, 50, 91, 92, 93, 94),  # Stores, room for people, the age, trade.
    *(27, 28, 29, 66, 67, 77, 85, 86, 87, 88, 89, 90, 97, *range(176, 184), 192, 193),  # Monks and their conversions.
    *(69, 78, 79, 189, 190, 191, 195, 208, 215, 216, 219, *range(221, 226), 236, 237, 238, 239),  # Work and income.
    *(241, 242, 243, 244, 245, 251, 254, *range(266, 270), 271, *range(287, 290), 291, 292, *range(295, 300)),
    *(203, 204, 209, 210, 211, 212, 272, 273, 276, 277),  # What he sees, and hills.
    *(234, 275, 283),  # How many buildings give a gift, a count of castles, and whether a gift stands inside.
    *range(502, 505),
    *(507, 510, 511, 512, *range(521, 529), 551, *range(560, 564)),  # Bonuses of the civilizations of antiquity.
}
ATTRIBUTES = {*range(28), 30, 34, *range(43, 55), *range(57, 78), 81, *range(100, 148), 161}
# What a "change technology" can set, beside its costs and its time: names, pictures and texts.
OF_TECHNOLOGIES = {-1, FOOD, WOOD, STONE, GOLD, 5, 7, 8, 11, 18}
PAID = {FOOD, WOOD, STONE, GOLD}
COUNTED = {501, 506, 508, 513}  # These only say how many there can be: heroes, and one change for each building.


def _attribute(kind: int, command: Command) -> str:
    known = command.c in ATTRIBUTES or (kind == SET and command.c in (PLACE, WHICH_PLACE))
    added = kind == TIMES and command.c == WHICH_PLACE and command.d == ADD_PLACE
    return "" if known or added else f"it changes the attribute {command.c} of things"


def _resource(command: Command) -> str:
    if command.a == FUNCTION:
        return "" if int(command.d) in FUNCTIONS else f"it runs the function {int(command.d)} of the game"
    return "" if command.a in RESOURCES | {CENTERS} else f"it changes the resource {command.a}"


def _of_technology(command: Command, *, late: bool) -> str:
    if command.b in OF_TECHNOLOGIES or (not late and command.b in (PLACE_OF_TECHNOLOGY, STATE_OF_TECHNOLOGY)):
        return ""
    return f"it changes another technology ({command.a}) in a way that we do not follow"


def reason(command: Command, *, late: bool = False) -> str:
    """Say what we do not understand of a command, or nothing. `late` means not before the match begins."""
    kind = ONE_BUILDING.get(command.kind, command.kind)
    if kind in OTHERS:
        return ""
    allied = ALLIED <= kind < 2 * ALLIED
    kind -= ALLIED if allied else 0
    if kind in (SET, PLUS, TIMES):
        return _attribute(kind, command)
    if kind in (CHANGE_RESOURCE, TIMES_RESOURCE):
        return _resource(command)
    if allied and late and kind in (ENABLE, CHANGE_TECHNOLOGY):
        return "it gives something to his allies"
    if kind == CHANGE_TECHNOLOGY:
        return _of_technology(command, late=late)
    return "" if kind in (ENABLE, UPGRADE, SPAWN, FORBID, TECHNOLOGY_COST, TECHNOLOGY_TIME) else f"command {kind}"


def _strange(costs: Cost) -> str:
    kinds = sorted(set(costs) - PAID - COUNTED)
    return f"it costs the resource {kinds[0]}" if kinds else ""


def _found(player: Player, off: Off) -> Iterator[tuple[str, str]]:
    reach, rules = player.reach(off), player.rules
    for people in (rules.people, *(player.tree.people(name) for name in rules.game.allies)):
        mine = people.tree if people is rules.people else ()
        for command in (*mine, *people.team):
            yield f"a bonus of the {rules.game.people}", reason(command)
    for number in sorted(reach.technologies & set(rules.technologies)):
        technology = rules.technologies[number]
        name = technology.name or f"the bonus [{technology.inside or number}]"
        yield name, _strange(technology.cost)
        for command in technology.does:
            yield name, reason(command, late=number not in rules.at_start)
    for number in sorted(reach.things):
        thing = player.tree.things[number]
        yield thing.called or f"[{thing.inside}]", _strange(thing.cost)


def unread(player: Player, off: Off) -> list[str]:
    """Give a sentence for each thing and technology in his reach that has something we do not understand."""
    found = dict.fromkeys(each for each in _found(player, off) if each[1])
    return [f"What {name} does is not known in full: {why}." for name, why in found]
