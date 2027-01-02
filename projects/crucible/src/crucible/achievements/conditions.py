"""Which achievements the kept battles have met. An old battle that did not record a number meets nothing with it.

Each asks for enemies of its tier: a battle below that difficulty meets nothing, and a run counts as its lowest win.
"""

from collections import Counter, defaultdict
from collections.abc import Callable, Mapping
from functools import cache

from crucible.achievements.book import Achievement
from crucible.feats.counts import mine
from crucible.field import YOU
from crucible.goals import KING
from crucible.melee import pool
from crucible.melee.fought import Fought
from crucible.melee.model import Side
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save
from crucible.report_numbers import KILLER

_IMPERIAL = 3  # the number of this age in the game
_CONVERSIONS = 20
_CURSES = 3
_SAME_MAP = 3
LEAST = (DIFFICULTIES[0], "moderate", "hard", "extreme")  # the lowest difficulty that counts for each tier
_SWAPPED = 3
_CIVILISATIONS = 3


def _told(fought: Fought, name: str, test: Callable[[int], bool]) -> bool:
    found = mine(fought).get(name)
    return found is not None and test(found)


def _hard(difficulty: str, least: str) -> bool:
    return DIFFICULTIES.index(difficulty) >= DIFFICULTIES.index(least)


def _fought_on(fought: Fought, least: str) -> bool:
    """Say whether it was played this high. An All In battle keeps the difficulty that set its pay beside that."""
    return _hard(fought.played_on or fought.rolled.difficulty, least)


def _others(fought: Fought) -> int:
    """Count the slots that held another piece. Your own in a higher version is none."""
    return sum(each.piece != each.base for each in fought.taken.swaps)


def _unedited(fought: Fought) -> bool:
    return not fought.taken.swaps and not fought.taken.lost


def _against(fought: Fought, enemies: int) -> bool:
    return len(fought.rolled.enemies) >= enemies


def _unbroken(fought: Fought) -> bool:
    return _told(fought, "buildings_lost", lambda n: n == 0)


def _common(fought: Fought) -> bool:
    return _told(fought, "most_unique_units", lambda n: n == 0)


def _all_relics(fought: Fought) -> bool:
    """Count what your ally holds as well."""
    there = mine(fought).get("relics_on_map", 0)
    side = fought.players[: 1 + bool(fought.rolled.ally)]
    return there > 0 and sum(each.numbers.get("relics") or 0 for each in side) >= there


def _king_taker(fought: Fought) -> bool:
    enemies = fought.players[1 + bool(fought.rolled.ally) :]
    every = len(enemies) == len(fought.rolled.enemies) and all(each.numbers.get(KILLER) == YOU for each in enemies)
    return fought.rolled.goal == KING.id and _against(fought, 3) and every


def _curse_breaker(fought: Fought) -> bool:
    fallen = zip(fought.rolled.enemies, fought.defeated, strict=False)
    return any(fell and len(enemy.curses) >= _CURSES for enemy, fell in fallen)


# Each asks one won battle.
_WON: Mapping[str, Callable[[Fought], bool]] = {
    "untouched": _unbroken,
    "royal_hunt": lambda f: f.rolled.goal == KING.id,
    "shield_brother": lambda f: bool(f.rolled.ally),
    "two_fronts": lambda f: _against(f, 2),
    "common_folk": _common,
    "faithful": _all_relics,
    "outmatched": lambda f: _against(f, 3),
    "late_to_the_feast": lambda f: _told(f, "age", lambda n: n < _IMPERIAL),
    "unbroken": _unbroken,
    "one_against_all": lambda f: _against(f, 7),
    "against_the_odds": lambda f: _against(f, 3),
    "king_taker": _king_taker,
    "eighth_wonder": lambda f: _told(f, "wonders_built", lambda n: n > 0),
    "silver_tongue": lambda f: _told(f, "conversions", lambda n: n >= _CONVERSIONS),
    "against_the_world": lambda f: _against(f, 7) and f.rolled.side is Side.ALONE,
    "untouchable": _unbroken,
    "plain_steel": _common,
}


@cache
def _spoils() -> frozenset[tuple[str, str]]:
    """Give each pair of boons of which the first makes the second useless."""
    return frozenset((each.id, other) for each in pool.load().modifiers for other in each.spoils)


def _own_goal(fought: Fought) -> bool:
    held = {each.id for each in fought.rolled.boons}
    return any(first in held and second in held for first, second in _spoils())


def _won_runs(save: Save, least: str) -> list[list[Fought]]:
    """Give the won battles of each run that were played this high."""
    found: defaultdict[int, list[Fought]] = defaultdict(list)
    for each in save.run_battles:
        if each.won and _fought_on(each, least):
            found[each.run].append(each)
    return list(found.values())


def _same_map(battles: list[Fought]) -> bool:
    return max(Counter(each.taken.map for each in battles if each.taken.map).values(), default=0) >= _SAME_MAP


def _finished(save: Save, least: str) -> list[Fought]:
    """Give the last battle of each finished run that was nowhere played lower than this.

    The run itself counts the lowest of its wins, so that wins from before its battles were kept are in it.
    """
    return [each for each in save.run_battles if each.cleared and _hard(each.easiest or each.rolled.difficulty, least)]


def _curses_broken(save: Save, least: str) -> bool:
    return any(_fought_on(each, least) and _curse_breaker(each) for each in (*save.battles, *save.run_battles))


_OVER_ALL: Mapping[str, Callable[[Save, str], bool]] = {
    "curse_breaker": _curses_broken,
    "first_crown": lambda save, least: bool(_finished(save, least)),
    "home_ground": lambda save, least: any(map(_same_map, _won_runs(save, least))),
    "own_goal": lambda save, least: any(_own_goal(each) for run in _won_runs(save, least) for each in run),
    "iron_crown": lambda save, least: bool(_finished(save, least)),
    "true_colours": lambda save, least: any(map(_unedited, _finished(save, least))),
    "three_banners": lambda save, least: len({each.taken.civ for each in _finished(save, least)}) >= _CIVILISATIONS,
    "patchwork": lambda save, least: any(_others(each) >= _SWAPPED for each in _finished(save, least)),
}


def met(one: Achievement, save: Save) -> bool:
    """Say whether the battles of the save have met the condition of this achievement, on its difficulty."""
    least = LEAST[one.tier]
    if one.id in _OVER_ALL:
        return _OVER_ALL[one.id](save, least)
    battles = (*save.battles, *save.run_battles)
    return any(each.won and _fought_on(each, least) and _WON[one.id](each) for each in battles)


NAMES = (*_WON, *_OVER_ALL)
