"""What a feat can count, worked out from all that the save keeps, so a feat added later counts what was done before.

A number that a battle did not record adds nothing. The battles of a Crucible run are not kept, so they count only
toward the runs themselves.
"""

from collections.abc import Callable, Mapping

from crucible.goals import KING
from crucible.melee.fought import Fought
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save

_MANY = 4  # enemies from which a win counts as outnumbered
_HOUR = 3600
_WHOLE_MAP = 100  # the game tells how much was explored in percent


def mine(fought: Fought) -> Mapping[str, int]:
    """Give the numbers of the player in a battle, none when the game told nothing."""
    return fought.players[0].numbers if fought.players else {}


def _total(name: str) -> Callable[[Save], int]:
    return lambda save: sum(mine(each).get(name, 0) for each in save.battles)


def _most(name: str) -> Callable[[Save], int]:
    return lambda save: max((mine(each).get(name, 0) for each in save.battles), default=0)


def _wins(save: Save) -> list[Fought]:
    return [each for each in save.battles if each.won]


def _streak(save: Save) -> int:
    longest = now = 0
    for each in save.battles:
        now = now + 1 if each.won else 0
        longest = max(longest, now)
    return longest


def _fallen(save: Save) -> int:
    """Count the enemies who fell while the player stood, whoever brought them down, as the pay does."""
    return sum(sum(each.defeated) for each in save.battles)


def _kings(save: Save) -> int:
    """Count them in battles for the King. The game does not tell who killed one."""
    return sum(sum(each.defeated) for each in save.battles if each.rolled.goal == KING.id)


def _cursed(save: Save) -> int:
    return sum(
        fell and bool(enemy.curses)
        for each in save.battles
        for enemy, fell in zip(each.rolled.enemies, each.defeated, strict=False)
    )


def _hard_wins(save: Save) -> int:
    hard = DIFFICULTIES.index("hard")
    return sum(DIFFICULTIES.index(each.rolled.difficulty) >= hard for each in _wins(save))


COUNTS: Mapping[str, Callable[[Save], int]] = {
    "wins": lambda save: len(_wins(save)),
    "streak": _streak,
    "fallen": _fallen,
    "kings": _kings,
    "cursed": _cursed,
    "hard_wins": _hard_wins,
    "outnumbered": lambda save: sum(len(each.rolled.enemies) >= _MANY for each in _wins(save)),
    "hours": lambda save: sum(each.length or 0 for each in save.battles) // _HOUR,
    "kills": _total("kills"),
    "razings": _total("razings"),
    "wood": _total("wood_gathered"),
    "food": _total("food_gathered"),
    "gold": _total("gold_gathered"),
    "stone": _total("stone_gathered"),
    "villagers": _total("villagers_created"),
    "technologies": _total("technologies"),
    "relics": _total("most_relics"),
    "explored_maps": lambda save: _total("explored")(save) // _WHOLE_MAP,
    "army": _most("most_military"),
    "runs_started": lambda save: save.runs_started,
    "runs_finished": lambda save: save.runs_finished,
    "items": lambda save: len(save.items),
}


def counted(save: Save) -> dict[str, int]:
    """Count everything."""
    return {name: count(save) for name, count in COUNTS.items()}


def civ_wins(save: Save) -> dict[str, int]:
    """Count the wins with each civilization that has one."""
    found: dict[str, int] = {}
    for each in _wins(save):
        if civ := each.taken.civ:
            found[civ] = found.get(civ, 0) + 1
    return found
