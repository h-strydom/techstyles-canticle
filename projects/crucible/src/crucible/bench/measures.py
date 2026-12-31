"""What a match has to read to show an effect, and what it has to read there.

This says it from the effect itself, not from the commands that give it, so that a wrong command does not agree with
its own expectation.
"""

from dataclasses import dataclass

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES, DAMAGE_CLASSES, PLAYER_RESOURCES
from crucible.give import commands

FROM_ONE = "times, from 1 where less stands"
RESOURCE, TECH_COST, TECH_TIME, ATTRIBUTE = "resource", "tech_cost", "tech_time", "attribute"
AVAILABLE, COUNT, HEALED, AGE = "available", "count", "healed", "age"
TECH_OFF = "tech_off"  # 1 when a technology is switched off, else 0.
WATCHED = (COUNT, HEALED)  # What only shows after some time.
LAST_STAGE, WATCH_STAGE = 4, 5
WAIT = 60  # Seconds of the game that a watching match waits.


@dataclass(frozen=True, order=True)
class Key:
    """One number that the script can read for a player."""

    kind: str
    number: int = 0
    attribute: int = 0  # The attribute, or the resource of a cost.
    damage_class: int = 0


@dataclass(frozen=True)
class Measure:
    """What one effect does to one number, from an age on."""

    key: Key
    op: str  # "times", "add", "is" or FROM_ONE
    value: float
    age: int


def _attribute(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    value = effect.value or 0.0
    op = {"add": "add", "set": "is"}.get(effect.do, "times")
    if effect.do == "faster":
        value = 1 / value
    damage = DAMAGE_CLASSES[effect.damage_class] if effect.stat in ("armor", "attack") else 0
    numbers = commands.numbers_of(catalogue, effect)
    age = commands.age_of(effect)
    stored = [Measure(Key(ATTRIBUTE, n, ATTRIBUTES[effect.stat], damage), op, value, age) for n in numbers]
    if effect.stat != "regeneration":
        return stored
    # The number is read in every age, so that one that comes too early is seen. That units heal is watched.
    healed = value * WAIT / 60
    return [*stored, *(Measure(Key(HEALED, n), op, healed, age) for n in numbers)]


def _research(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    value, age = effect.value or 0.0, commands.age_of(effect)
    technologies = commands.technologies_of(catalogue, effect)
    if effect.do in ("techs_time", "techs_set_time"):
        op = "times" if effect.do == "techs_time" else "is"
        return [Measure(Key(TECH_TIME, n), op, value, age) for n in technologies]
    costs = [each.title() for each in effect.resources] or list(commands.COSTS)
    return [
        Measure(Key(TECH_COST, n, commands.COSTS.index(each)), "times", value, age)
        for n in technologies
        for each in costs
    ]


def measures(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    """Give what a match reads for one effect.

    Raises:
        UndeliverableError: nothing gives the effect, or these numbers cannot show it.
    """
    _ = commands.commands(catalogue, effect)
    if effect.do in ("train", "forbid") and catalogue.elite_of(effect.on):
        raise commands.UndeliverableError("a unit with an Elite form is tried in a castle match")
    value, age = effect.value or 0.0, commands.age_of(effect)
    if effect.do in commands.NUMBERS:
        return _attribute(catalogue, effect)
    if effect.do in ("give", "player_times"):
        op = "add" if effect.do == "give" else "times"
        if effect.stat == "monk_heal":
            op = FROM_ONE
        return [Measure(Key(RESOURCE, PLAYER_RESOURCES[effect.stat]), op, value, age)]
    if effect.do in ("techs_cost", "techs_time", "techs_set_time"):
        return _research(catalogue, effect)
    if effect.do == "forbid_research":
        return [Measure(Key(TECH_OFF, n), "is", 1.0, age) for n in commands.technologies_of(catalogue, effect)]
    things = commands.things_of(catalogue, effect.on)
    if effect.do in ("train", "forbid"):
        there = 1.0 if effect.do == "train" else 0.0
        return [Measure(Key(AVAILABLE, n), "is", there, age) for each in things.values() for n in each]
    return [Measure(Key(COUNT, min(things.values())[0]), "add", value, age)]


def slot(key: Key) -> object:
    """Name what two pieces of one player must not both touch."""
    return ("things", key.number) if key.kind in WATCHED else key
