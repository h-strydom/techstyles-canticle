"""Says what a player of a mission may build: the limits that change something, and who gets a Wonder."""

from collections.abc import Iterable

from ror_missions import tree
from ror_missions.names import civilization_name, object_name
from ror_missions.originals import AGES, MODES, SWITCHED, Original, Player

AGE_NAMES = AGES[:4]
WONDER = "Wonder"


def reached(player: Player, off: Iterable[str], people: str | None = None) -> tree.Reach:
    """Find out what a player can have when these buildings and ages are off."""
    start = min(AGES.index(player.age), len(AGE_NAMES) - 1)
    standing = {object_name(thing.kind) for thing in player.objects} & set(tree.BUILDINGS)
    return tree.reach(civilization_name(player.civilization) if people is None else people, start, off, standing)


def limits(player: Player) -> tuple[list[str], dict[str, str]]:
    """Give the switched-off buildings that change something, and why the others change nothing.

    The Wonder is left out, because it has a rule of its own. A Town Center always counts, because a player without one
    can found the first as at a nomad start.
    """
    ages = [name for name in player.switched_off if name in AGES]
    off = [name for name in SWITCHED if name in player.switched_off and name not in (*AGES, WONDER)]
    by_age = reached(player, ages, people="").things[0]
    by_people = reached(player, ages).things[0]
    left, implied = reached(player, player.switched_off), dict[str, str]()
    for name in reversed(off):
        others = [each for each in off if each != name and each not in implied]
        if name == tree.CENTER or reached(player, [*ages, *others]) != left:
            continue
        if name not in by_age:
            implied[name] = "already out by the age"
        elif name not in by_people:
            implied[name] = "which this people never has"
        else:
            implied[name] = "already out by what is switched off before it"
    return [name for name in off if name not in implied], implied


def wonder_builders(original: Original) -> list[Player]:
    """Give the players to whom a Wonder is of use, so that the mission allows it.

    It is of use when the standard rules count it, when somebody has to own one, and when somebody has to lose one that
    does not stand yet.
    """
    wanted: set[int] = set()
    for player in original.players:
        for condition in player.conditions:
            if object_name(condition.object_kind) != WONDER:
                continue
            if condition.kind.startswith("create"):
                wanted.add(player.number)
            if condition.kind == "destroy several":
                wanted.add(condition.player)
    if original.victory["mode"] == MODES.index("standard"):
        wanted |= {player.number for player in original.players}
    return [
        player
        for player in original.players
        if player.number in wanted and WONDER in reached(player, player.switched_off).things[0]
    ]
