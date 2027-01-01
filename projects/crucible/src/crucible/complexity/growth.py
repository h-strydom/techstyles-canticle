"""How much a higher version of a piece grows against Normal: its numbers, and how much they reach.

Effects are compared kind by kind (verb, stat, class of damage), each by its value in the Imperial Age.

- Number: for each different number that Normal has of the kind, what the version gives the same targets against it,
  and the mean of these. So a large number does not hide that a smaller one beside it grew. Where no target of Normal
  is named any more, the largest numbers are compared.
- Reach: the units or technologies that the kind names, an Elite form and the forms in brackets counted with their
  unit. Each doubling of them adds half: a list says more units than one civilization has, so the plain ratio would
  make a wider list count many times over.

The growth is 1, plus what the number gained, plus that of the reach, of the kind where this is most. A new effect and
a thing that becomes free or unlimited are no number: those are set by hand.
"""

import math
import re
from collections import defaultdict
from statistics import fmean

from crucible.civs.ladder import LESS_IS_MORE, Key, strengths
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Piece

_FACTORS = ("times", "player_times", "bonus_damage", "attack_mul", "building_attack_mul")  # Added up as logarithms.
_SWITCHES = ("rage", "strong_together", "livestock_safe", "reveal", "techs_apply_to")  # 1 and 2 name a scope.
_PLAIN_KEY = 7  # A longer key only says that the whole team, or level ground, goes with one of these.
_EVERY = "every "

type _Numbers = dict[tuple[str, ...], float]  # By resource, unit and technology.


def _gain(key: Key, worth: float) -> float:
    """Give the number as a player reads it: 30 for 30% or for 30 more."""
    do, stat = key[0], key[1]
    if do in _FACTORS:
        sign = -1 if do == "times" and stat in LESS_IS_MORE else 1
        return abs(math.exp(sign * worth) - 1)
    return worth - 1 if do == "faster" else worth


def _units(catalogue: Catalogue, target: str) -> set[str]:
    """Give the units that a target stands for, as a player counts them."""
    if not target.startswith(_EVERY):
        named = [target]
    elif target == f"{_EVERY}building":
        named = catalogue.groups["all_buildings"].things
    else:
        named = [each for group in catalogue.groups.values() if not group.every for each in group.things]
    return {re.sub(r"^Elite | \(.*\)$", "", each) for each in named}


def _numbers(catalogue: Catalogue, effects: tuple[Effect, ...]) -> dict[Key, _Numbers]:
    found: defaultdict[Key, _Numbers] = defaultdict(dict)
    for key, worth in strengths(catalogue, effects).items():
        if len(key) != _PLAIN_KEY or key[-1] != "imperial" or key[0] in _SWITCHES or not 0 < worth < math.inf:
            continue
        _, _, _, resource, thing, technology, _ = key
        for unit in _units(catalogue, thing):
            where = (resource, unit, technology)
            found[key[:3]][where] = max(_gain(key, worth), found[key[:3]].get(where, 0))
    return found


def _added(low: _Numbers, high: _Numbers) -> float:
    """Give what one kind of effect gained, as a share of Normal."""
    by_number: defaultdict[float, list[float]] = defaultdict(list)
    for where, number in low.items():
        if where in high:
            by_number[round(number, 2)].append(high[where] / number)
    ratios = [fmean(each) for each in by_number.values()]
    number = fmean(ratios) if ratios else max(high.values()) / max(low.values())
    return max(number - 1, 0) + math.log2(max(len(high) / len(low), 1)) / 2


def growth(catalogue: Catalogue, piece: Piece, version: str) -> float:
    """Give how many times Normal this version is, 1 where nothing that can be counted grows."""
    low = _numbers(catalogue, piece.versions["normal"])
    high = _numbers(catalogue, piece.versions[version])
    return 1 + max((_added(numbers, high[kind]) for kind, numbers in low.items() if kind in high), default=0.0)
