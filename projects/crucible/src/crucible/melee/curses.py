"""Spends the points of one enemy on curses: it takes some, then raises what it took."""

import random
from collections.abc import Sequence

from crucible.melee.model import Chosen
from crucible.melee.pool import Modifier


def chosen(modifier: Modifier, level: int = 1) -> Chosen:
    """Give a modifier at a level."""
    return Chosen(modifier.id, modifier.name, level, modifier.points * level)


def _take(able: Sequence[Modifier], points: int, rng: random.Random) -> tuple[dict[Modifier, int], int]:
    taken: dict[Modifier, int] = {}
    while free := [each for each in able if each not in taken and each.points <= points]:
        found = rng.choice(free)
        taken[found] = 1
        points -= found.points
    return taken, points


def _raise(taken: dict[Modifier, int], points: int, rng: random.Random) -> int:
    while up := [each for each, level in taken.items() if level < each.levels and each.points <= points]:
        found = rng.choice(up)
        taken[found] += 1
        points -= found.points
    return points


def spend(curses: Sequence[Modifier], points: int, rng: random.Random) -> tuple[Chosen, ...]:
    """Roll the curses of one enemy. A curse without a last level takes what no other can."""
    ends = [each for each in curses if each.levels]
    endless = [each for each in curses if not each.levels]
    taken, left = _take(ends, points, rng)
    left = _raise(taken, left, rng)
    if fits := [each for each in endless if each.points <= left]:
        found = rng.choice(fits)
        taken[found] = left // found.points
    return tuple(chosen(each, level) for each, level in taken.items())
