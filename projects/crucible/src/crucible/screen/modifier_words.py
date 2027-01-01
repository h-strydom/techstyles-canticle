"""What a Global, a Boon or a Curse does, in one form: the number first, then what it changes, then for whom.

"+200 starting gold", "-20% cost: Stable units", "+1 pierce attack: Skirmishers". The same number is said once.
Several levels are counted up, so that the text says what the battle has. The names of the groups and the words for
the numbers are those of the cards of the civilizations.
"""

from collections.abc import Sequence
from dataclasses import replace
from functools import cache

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.special import at_start
from crucible.civs.words import Words
from crucible.give.commands import things_of

_UNIT_COSTS = ("food", "wood", "gold")
_MOST_BUILDINGS = 8  # more than these, and it is every building that matters to a player


@cache
def _buildings() -> frozenset[int]:
    return frozenset(each.ID for each in BuildingInfo)


def _are_buildings(catalogue: Catalogue, targets: tuple[str, ...]) -> bool:
    things = things_of(catalogue, targets)  # a building has further numbers, for the forms that it takes
    return all(_buildings() & set(numbers) for numbers in things.values())


def _join(words: Sequence[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _who(catalogue: Catalogue, effect: Effect) -> str:
    if not effect.on:
        return ""
    if len(effect.on) > _MOST_BUILDINGS and _are_buildings(catalogue, effect.on):
        return "all buildings"
    return Words(catalogue).names(effect.on)


def _percent(factor: float) -> str:
    return f"{round((factor - 1) * 100):+d}%"


def _given(catalogue: Catalogue, effect: Effect, level: int) -> tuple[str, str]:
    """Give the change and what it changes, of what a player gets once."""
    count = (effect.value or 0.0) * level
    if effect.do == "start_units":
        named = at_start(replace(effect, value=count), Words(catalogue))
        if named == "Villager (Male)":  # the script gives one of the two, and to a player it is a Villager
            named = "Villager" if count == 1 else "Villagers"
        return f"{count:+g}", f"starting {named}"
    return f"{count:+g}", "population limit" if effect.stat == "population_cap" else f"starting {effect.stat}"


def _what(catalogue: Catalogue, effect: Effect) -> str:
    """Name the number that an effect changes."""
    if effect.do == "faster":
        return "training speed" if effect.stat == "train_time" else "attack speed"
    if effect.stat.endswith("_cost"):
        return f"{effect.stat.removesuffix('_cost')} cost"
    return Words(catalogue).stat(effect)


def _counted(catalogue: Catalogue, effect: Effect, level: int) -> tuple[str, str]:
    """Give the change and what it changes, of one effect."""
    value = effect.value or 0.0
    if effect.do in ("give", "start_units"):
        return _given(catalogue, effect, level)
    if effect.do == "add":
        return f"{value * level:+g}", _what(catalogue, effect)
    if effect.stat == "train_time" and _are_buildings(catalogue, effect.on):
        return _percent(1 / value**level), "build time"
    return _percent(value**level), _what(catalogue, effect)


def _named(whats: list[str]) -> str:
    """Say several things that change by one number."""
    if all(each.endswith(" cost") for each in whats):
        costs = [each.removesuffix(" cost") for each in whats]
        # What costs all that a unit can cost is its cost.
        return "cost" if set(costs) >= set(_UNIT_COSTS) else f"{_join(costs)} cost"
    if all(each.startswith("starting ") for each in whats):
        return f"starting {_join([each.removeprefix('starting ') for each in whats])}"
    return _join(whats)


def said(catalogue: Catalogue, effects: tuple[Effect, ...], level: int = 1) -> str:
    """Give the text of the effects of a modifier at a level."""
    if all(each.do in ("forbid", "no_woods") for each in effects):
        named = [name for each in effects if each.do == "forbid" for name in each.on]
        return f"No {Words(catalogue).names(tuple(named), one=True)}" if named else "No trees on the map"
    if all(each.do == "techs_cost" for each in effects):
        value = _percent((effects[0].value or 0.0) ** level)
        named = tuple(name for each in effects for name in each.technologies)
        return f"{value} cost: {Words(catalogue).technologies(named)}"
    changes: dict[tuple[str, str], list[str]] = {}  # by the number and who gets it
    for each in effects:
        change, what = _counted(catalogue, each, level)
        who = "" if each.do == "start_units" else _who(catalogue, each)
        changes.setdefault((change, who), []).append(what)
    armour = ["melee armour", "pierce armour"]
    parts: list[str] = []
    for (change, who), whats in changes.items():
        head = f"{change}/{change} armour" if whats == armour else f"{change} {_named(whats)}"
        parts.append(f"{head}: {who}" if who else head)
    return "; ".join(parts)
