"""Checks that a higher version of a piece is at least as strong, takes nothing away and reads differently.

Each effect becomes numbers, one for each target and age, where nought is "no change" and more is better for the
player. Two versions are compared number by number.
"""

import math
from collections.abc import Iterator
from itertools import pairwise

from crucible.civs.load import Catalogue
from crucible.civs.model import AGES, VERSIONS, Effect, Piece
from crucible.civs.words import Words

# Attributes where a smaller number is better.
LESS_IS_MORE = ("food_cost", "wood_cost", "gold_cost", "stone_cost", "reload_time", "train_time", "population")
# Verbs whose value is a share of what is paid or suffered: 1 is no change.
_SHARES = ("techs_cost", "techs_time", "techs_cost_all", "market_fee", "enemy_relic_rate", "repair_cost")
_GAINS = (
    "gather_mul",
    "dropoff_mul",
    "tech_effects",
    "heal_range",
    "food_held",
    "livestock_food",
    "accuracy",
    "lasts_longer",
)
# What the game takes with a piece. A higher version may leave it out.
_DRAWBACKS = ("crusade_limit", "donjon_replaces")
# What a higher version may give in place of a thing.
_BETTER = {"Scouting Horse": "Scout Cavalry"}
_EVERY = "every "
_CLOSE = 0.003  # The data rounds the steps of the ages to four places.

type Key = tuple[str, ...]


def _targets(catalogue: Catalogue, effect: Effect) -> list[tuple[str, str]]:
    """Give each pair of a thing, with who or where goes with it, and a technology that the effect names."""

    def spread(names: tuple[str, ...], kind: str) -> list[str]:
        found: list[str] = []
        for name in names:
            if not name.startswith("@"):
                found.append(name)
                continue
            group = catalogue.groups[name[1:]]
            found += [_EVERY + group.every] if group.every else getattr(group, kind)
        return found

    skipped = set(spread(effect.but, "things"))
    things = [each for each in spread(effect.on, "things") if each not in skipped] or [""]
    held_back = set(spread(effect.but_technologies, "technologies"))
    technologies = [e for e in spread(effect.technologies, "technologies") if e not in held_back] or [""]
    others = spread((*effect.by, *effect.source, *effect.at), "things") or [""]
    pairs = [(f"{thing}|{other}" if other else thing, t) for thing in things for other in others for t in technologies]
    return list(dict.fromkeys(pairs))  # Two lists can name one thing, which gets the effect once.


def _strength(effect: Effect, before: float) -> float:
    """Add one effect to what the same key already has."""
    value = effect.value
    sign = -1 if effect.stat in LESS_IS_MORE and effect.do in ("times", "add", "give") else 1
    if effect.do in ("times", "player_times", "bonus_damage", "attack_mul", "building_attack_mul"):
        # Times nought is "free": no discount comes near it.
        return before + sign * (-math.inf if value == 0 else math.log(1 if value is None else value))
    if effect.do in ("add", "give"):
        return before + sign * (value or 0)
    if effect.do in _SHARES:
        return 1 - next(each for each in (effect.sets, effect.times, value, 0) if each is not None)
    if effect.do in _GAINS and value != 1:
        return (value or 1) - 1
    if value is None:
        return math.inf if effect.do == "extra_town_centers" else 1
    return abs(value)


def strengths(catalogue: Catalogue, effects: tuple[Effect, ...]) -> dict[Key, float]:
    """Give what a list of effects is worth, for each thing and age."""
    found: dict[Key, float] = {}
    for effect in sorted(effects, key=lambda e: AGES.index(e.from_age or AGES[0])):
        for thing, technology in _targets(catalogue, effect):
            for resource in effect.resources or ("",):
                for age in AGES[AGES.index(effect.from_age or AGES[0]) :]:
                    where = (effect.damage_class, resource, thing, technology, age)
                    key = (effect.do, effect.stat, *where)
                    drawback = effect.do == "as_game" and effect.stat in _DRAWBACKS
                    found[key] = -1 if drawback else _strength(effect, found.get(key, 0))
                    for extra, is_there, worth in (
                        ("team", effect.team, 1),
                        ("level ground", effect.equal_ground, 1),
                        ("within", effect.within, effect.within),
                    ):
                        if is_there:
                            found[(extra, *key)] = worth
    return found


def _covering(higher: dict[Key, float], key: Key) -> float:
    """Find what the higher version has for a key of the lower one, also when it names it in a wider way."""
    if key in higher:
        return higher[key]
    head, (resource, thing, technology, age) = key[:-4], key[-4:]
    wider = [(*head, "", thing, technology, age), (*head, resource, _BETTER.get(thing, thing), technology, age)]
    wider += [(*head, resource, _EVERY + kind, technology, age) for kind in ("building", "unit")]
    # What he starts with, he neither pays nor waits for.
    if head[-3] in ("techs_cost", "techs_time"):
        wider.append((*head[:-3], "start_techs", "", "", resource, thing, technology, age))
    return next((higher[each] for each in wider if each in higher), 0)


def _step(catalogue: Catalogue, piece: Piece, lower: str, higher: str) -> Iterator[str]:
    low = strengths(catalogue, piece.versions[lower])
    high = strengths(catalogue, piece.versions[higher])
    name = f"{piece.key} {higher}:"
    if low == high:
        yield f"{name} same effect as {lower}"
    weaker = sorted(
        {" ".join(filter(None, key)) for key, worth in low.items() if _covering(high, key) < worth - _CLOSE}
    )
    if weaker:
        yield f"{name} weaker than {lower} in {weaker[0]} and {len(weaker) - 1} more"
    taken = sorted({" ".join(filter(None, key)) for key, worth in high.items() if key not in low and worth < -_CLOSE})
    if taken:
        yield f"{name} takes away in {taken[0]} and {len(taken) - 1} more"
    words = Words(catalogue)
    if words.card(piece, lower) == words.card(piece, higher):
        yield f"{name} same card as {lower}"


def faults(catalogue: Catalogue) -> list[str]:
    """List every step from one version to the next that does not go up."""
    found: list[str] = []
    for piece in catalogue.pieces.values():
        for lower, higher in pairwise(each for each in VERSIONS if each in piece.versions):
            found += _step(catalogue, piece, lower, higher)
    return found
