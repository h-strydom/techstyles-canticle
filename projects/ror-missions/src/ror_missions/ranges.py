"""Finds opponents whose mounted shooters reach further than anything that you have at the start.

Such an opponent can shoot, step back and shoot again, and nothing of yours answers it. The ranges are tiles, read from
the data file of AoE1 DE (`Data/empires.dat`) on 2026-12-25. Ships are left out.
"""

from ror_missions.allowed import AGE_NAMES, reached
from ror_missions.names import object_name
from ror_missions.originals import AGES, Original, Player

AGAINST = 3  # The stance of an enemy in the file.
MOUNTED = ("Chariot Archer", "Horse Archer", "Heavy Horse Archer")
RANGES = {
    **{"Slinger": 4, "Bowman": 5, "Improved Bowman": 6, "Composite Bowman": 7, "Elephant Archer": 7},
    **dict.fromkeys(MOUNTED, 7),
    **{"Ballista": 9, "Helepolis": 10, "Stone Thrower": 10, "Catapult": 12, "Heavy Catapult": 13},
    **{"Xu Fu": 9, "Odysseus": 10},
}


def _names(player: Player) -> set[str]:
    return {object_name(thing.kind) for thing in player.objects}


def longest_range(player: Player) -> int:
    """Give the longest range of the soldiers whom a player has at the start. Swords reach 0 tiles."""
    return max((RANGES.get(name, 0) for name in _names(player)), default=0)


def _trains(player: Player) -> list[str]:
    """Give the mounted shooters that he can train in his first age, if he has an Archery Range and a villager."""
    names = _names(player)
    if not {"Archery Range", "Villager"} <= names:
        return []
    later = AGE_NAMES[min(AGES.index(player.age), len(AGE_NAMES) - 1) + 1 :]
    kinds = reached(player, [*player.switched_off, *later]).things[1]
    return [name for name in MOUNTED if name in kinds]


def outranging(original: Original, person: Player) -> list[tuple[Player, list[str], list[str]]]:
    """Give each enemy whose mounted shooters outrange you, with those on the map and those that he can train."""
    own = longest_range(person)
    found: list[tuple[Player, list[str], list[str]]] = []
    for player in original.players:
        against = player is not person and AGAINST in (
            player.stances[person.number - 1],
            person.stances[player.number - 1],
        )
        if not against or own >= RANGES[MOUNTED[0]]:
            continue
        here = [name for name in MOUNTED if name in _names(player)]
        trains = [name for name in _trains(player) if name not in here]
        if here or trains:
            found.append((player, here, trains))
    return found
