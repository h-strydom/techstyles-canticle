"""What a match has to read to show an effect, and what it has to read there.

This says it from the effect itself, not from the commands that give it, so that a wrong command does not agree with
its own expectation. For the game's own commands it says it from the data's list (`Borrowed.expects`), not from what we
chose to send. What we add to that list by hand is in both.
"""

from dataclasses import dataclass

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES, DAMAGE_CLASSES, PLAYER_RESOURCES
from crucible.give import commands
from crucible.give.later import elites
from crucible.give.model import Change

FROM_ONE = "times, from 1 where less stands"
RESOURCE, TECH_COST, TECH_TIME, ATTRIBUTE = "resource", "tech_cost", "tech_time", "attribute"
UNJUDGED = "unjudged"  # Read, and held free of other pieces, but no value is expected.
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
    op: str  # "times", "add", "is", FROM_ONE or UNJUDGED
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
    op = "add" if effect.do in ("techs_add", "techs_add_time") else "times"
    if effect.do in ("techs_time", "techs_set_time", "techs_add_time"):
        op = "is" if effect.do == "techs_set_time" else op
        return [Measure(Key(TECH_TIME, n), op, value, age) for n in technologies]
    costs = [each.title() for each in effect.resources] or list(commands.COSTS)
    return [
        Measure(Key(TECH_COST, n, commands.COSTS.index(each)), op, value, age) for n in technologies for each in costs
    ]


# What a unit costs, by the number of the attribute: all of it goes to gold, or its gold goes to the largest of them.
ALL_TO_GOLD, TAKES_GOLD = "all_costs", "takes_gold"


def _moved(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    numbers, age = commands.numbers_of(catalogue, effect), commands.age_of(effect)
    gold, others = ATTRIBUTES["gold_cost"], [ATTRIBUTES[f"{each}_cost"] for each in ("food", "wood", "stone")]
    ops = (ALL_TO_GOLD, "is") if effect.do == "gold_only" else ("is", TAKES_GOLD)
    found: list[Measure] = []
    for number in numbers:
        found.append(Measure(Key(ATTRIBUTE, number, gold), ops[0], 0.0, age))
        found += [Measure(Key(ATTRIBUTE, number, each), ops[1], 0.0, age) for each in others]
    return found


# A unit that a script can read for a class of the game, by the class's number in XS.
_ONE_OF = {906: 74, 918: 125}
_STOCKPILES = (0, 1, 2, 3)
_EFFECT_FUNCTION = 33  # Setting this player number runs a function of the game, which no reading shows.
_OF_ATTRIBUTE = {"cSetAttribute": "is", "cAddAttribute": "add", "cMulAttribute": "times"}


def _command(command: Change) -> Measure:
    how, target, value, age = command.effect, command.target, command.value, command.age
    if how in _OF_ATTRIBUTE:
        attribute, damage, op = int(command.what), 0, _OF_ATTRIBUTE[how]
        if attribute in (ATTRIBUTES["armor"], ATTRIBUTES["attack"]):
            damage, amount = divmod(round(abs(value)), 256)
            value = -amount if value < 0 else amount / 100 if op == "times" else amount
        return Measure(Key(ATTRIBUTE, _ONE_OF.get(target, target), attribute, damage), op, value, age)
    if how in ("cModResource", "cMulResource") and target != _EFFECT_FUNCTION:
        op = "times" if how == "cMulResource" else "add" if command.what == "cAttributeAdd" else "is"
        # The data takes back what an Age advance pays for a research. The bench forces the Ages, so no value holds.
        if op == "add" and value < 0 and target in _STOCKPILES:
            op = UNJUDGED
        return Measure(Key(RESOURCE, target), op, value, age)
    if how == "cEnableObject":
        return Measure(Key(AVAILABLE, target), "is", float(command.what == "cAttributeEnable"), age)
    if how == "cDisableTech":
        return Measure(Key(TECH_OFF, target), "is", 1.0, age)
    raise commands.UndeliverableError("a match of the bench cannot read what this command does")


def measures(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    """Give what a match reads for one effect.

    Raises:
        UndeliverableError: nothing gives the effect, or these numbers cannot show it.
    """
    _ = commands.commands(catalogue, effect)  # Refuses what nothing gives.
    if effect.do == "as_game":
        return [_command(each) for each in commands.borrowed_changes(effect, catalogue.borrowed[effect.stat].expects)]
    return _named(catalogue, effect)


def _named(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    """Give what a match reads for an effect that names what it changes."""
    if effect.do in ("train", "forbid") and catalogue.elite_of(effect.on):
        raise commands.UndeliverableError("a unit with an Elite form is tried in a castle match")
    value, age = effect.value or 0.0, commands.age_of(effect)
    if effect.do in commands.NUMBERS:
        return _attribute(catalogue, effect)
    if effect.do in ("give", "player_times", "player_set"):
        op = {"give": "add", "player_times": "times", "player_set": "is"}[effect.do]
        if effect.stat == "monk_heal" and effect.do != "player_set":
            op = FROM_ONE
        return [Measure(Key(RESOURCE, PLAYER_RESOURCES[effect.stat]), op, value, age)]
    if effect.do in ("techs_cost", "techs_time", "techs_set_time", "techs_add", "techs_add_time"):
        return _research(catalogue, effect)
    return _others(catalogue, effect)


def _others(catalogue: Catalogue, effect: Effect) -> list[Measure]:
    """Give what a match reads for what changes no number by itself."""
    value, age = effect.value or 0.0, commands.age_of(effect)
    if effect.do in ("forbid_research", "no_elite"):
        named = [elites()[name] for name in effect.on]
        off = named if effect.do == "no_elite" else commands.technologies_of(catalogue, effect)
        return [Measure(Key(TECH_OFF, n), "is", 1.0, age) for n in off]
    if effect.do == "start_age":
        return [Measure(Key(AGE), "is", value, age)]
    if effect.do == "relics_at_home":
        return []  # they stand in the scenario, and nothing that the script reads is theirs
    if effect.do in ("gold_only", "gold_into"):
        return _moved(catalogue, effect)
    things = commands.things_of(catalogue, effect.on)
    if effect.do in ("train", "forbid", "keep_off", "elite"):
        there = 1.0 if effect.do in ("train", "elite") else 0.0
        skipped = commands.things_of(catalogue, effect.but)
        kept = {name: each for name, each in things.items() if name not in skipped}
        return [Measure(Key(AVAILABLE, n), "is", there, age) for each in kept.values() for n in each]
    return [Measure(Key(COUNT, min(things.values())[0]), "add", value, age)]


def slot(key: Key) -> object:
    """Name what two pieces of one player must not both touch."""
    return ("things", key.number) if key.kind in WATCHED else key
