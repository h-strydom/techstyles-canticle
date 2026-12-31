"""Turns one effect into what the script does for one player. What nothing here does, a battle does not give.

The names starting with "c" are constants of XS, from https://ugc.aoe2.rocks/general/xs/constants/constants/, and the
functions from https://ugc.aoe2.rocks/general/xs/functions/functions/. None of it was yet seen in AoE2 DE.
"""

from dataclasses import asdict
from typing import cast

from crucible.civs.delivery import Way, of_effect
from crucible.civs.load import CLASS, Catalogue
from crucible.civs.model import AGES, Effect
from crucible.civs.official import ATTRIBUTES, DAMAGE_CLASSES, PLAYER_RESOURCES
from crucible.give import elite
from crucible.give.model import Change, Command, Gift

NUMBERS = ("times", "add", "faster")
COSTS = ("Food", "Wood", "Stone", "Gold")  # In the order of the game's resource numbers.
_DAMAGE_PER_CLASS = 256  # The game's data packs a class and an amount into one value.
_ARMED = ("melee", "pierce")  # For others a unit may first need the class (F-0011).
# Player resources that have a value without any bonus. The bonus to the population limit is 0 for all but Goths.
_HAS_A_VALUE = ("farm_food", "relic_gold_rate")
ON_THE_MAP = ("no_woods",)  # the map gives these when it is drawn, so the script does nothing for them
_USED = {"do", "stat", "damage_class", "on", "but", "technologies", "but_technologies", "resources"}


class UndeliverableError(Exception):
    """Nothing gives this effect yet. The message says why."""


def things_of(catalogue: Catalogue, names: tuple[str, ...]) -> dict[str, tuple[int, ...]]:
    """Write out targets as names with their numbers.

    Raises:
        UndeliverableError: a target is a class of the game, or a list by a rule.
    """
    found: dict[str, tuple[int, ...]] = {}
    for name in names:
        if name.startswith(CLASS):
            raise UndeliverableError("it names a class of the game")
        if not name.startswith("@"):
            found[name] = catalogue.things[name]
            continue
        group = catalogue.groups[name[1:]]
        if group.every:
            raise UndeliverableError("it names every building or unit, which needs the technology tree")
        found.update({each: catalogue.things[each] for each in group.things})
    return found


def numbers_of(catalogue: Catalogue, effect: Effect) -> tuple[int, ...]:
    """Give the numbers of all units and buildings that an effect reaches."""
    skipped = things_of(catalogue, effect.but)
    found = things_of(catalogue, effect.on)
    return tuple(sorted({n for name, numbers in found.items() if name not in skipped for n in numbers}))


def technologies_of(catalogue: Catalogue, effect: Effect) -> tuple[int, ...]:
    """Give the numbers of the technologies that an effect reaches."""

    def names(targets: tuple[str, ...]) -> list[str]:
        found: list[str] = []
        for name in targets:
            found += catalogue.groups[name[1:]].technologies if name.startswith("@") else [name]
        return found

    skipped = names(effect.but_technologies)
    return tuple(sorted({catalogue.technologies[n][0] for n in names(effect.technologies) if n not in skipped}))


def age_of(effect: Effect) -> int:
    """Give the age from which an effect holds."""
    return AGES.index(effect.from_age) if effect.from_age else 0


def _refuse_unread(effect: Effect) -> None:
    known = _USED | {"value", "from_age", "team"}  # "team" has a refusal of its own
    fields = cast("dict[str, object]", asdict(effect))
    extra = sorted(name for name, value in fields.items() if name not in known and value)
    if extra:
        raise UndeliverableError(f"it says {', '.join(extra)}, which nothing reads yet")
    if effect.value is None and effect.do not in ("train", "forbid", "forbid_research", *ON_THE_MAP):
        raise UndeliverableError("it has no value")


def _attribute(catalogue: Catalogue, effect: Effect) -> list[Command]:
    delivery = of_effect(effect)
    if effect.stat not in ATTRIBUTES or (delivery.way >= Way.UNSURE):
        raise UndeliverableError(f"we know no command for {effect.stat}: {delivery.why}")
    if effect.stat == "work_rate" and effect.on == ("@monks",):
        raise UndeliverableError("how fast Monks heal is not a work rate")
    value = effect.value or 0.0
    if effect.do == "faster":
        value = 1 / value
    if effect.stat in ("armor", "attack"):
        if effect.damage_class not in _ARMED or effect.do != "add":
            raise UndeliverableError(f"{effect.do} {effect.stat} against {effect.damage_class} is not built")
        packed = DAMAGE_CLASSES[effect.damage_class] * _DAMAGE_PER_CLASS + abs(value)
        value = packed if value >= 0 else -packed
    how = "cAddAttribute" if effect.do == "add" else "cMulAttribute"
    return [
        Change(age_of(effect), how, number, str(ATTRIBUTES[effect.stat]), value)
        for number in numbers_of(catalogue, effect)
    ]


def _resource(effect: Effect) -> list[Command]:
    if effect.stat not in PLAYER_RESOURCES:
        raise UndeliverableError(f"we know no player resource for {effect.stat}")
    number = PLAYER_RESOURCES[effect.stat]
    if effect.do == "player_times" and effect.stat not in _HAS_A_VALUE:
        raise UndeliverableError(f"{effect.stat} is nothing until something is added, so a factor does nothing")
    how, what = ("cModResource", "cAttributeAdd") if effect.do == "give" else ("cMulResource", "0")
    return [Change(age_of(effect), how, number, what, effect.value or 0.0)]


def _research(catalogue: Catalogue, effect: Effect) -> list[Command]:
    if effect.do == "forbid_research":
        return [Change(0, "cDisableTech", n, "0", 0) for n in technologies_of(catalogue, effect)]
    if effect.do == "techs_time":
        whats = ["cAttrMulTime"]
    else:
        costs = [each.title() for each in effect.resources] or list(COSTS)
        whats = [f"cAttrMul{each}Cost" for each in costs]
    return [
        Change(age_of(effect), "cModifyTech", number, what, effect.value or 0.0)
        for number in technologies_of(catalogue, effect)
        for what in whats
    ]


def _units(catalogue: Catalogue, effect: Effect, way: str) -> list[Command]:
    things = things_of(catalogue, effect.on)
    if found := catalogue.elite_of(effect.on):
        if effect.do == "train":
            if found.at != elite.CASTLE:
                raise UndeliverableError("only a Castle is known to have a free button for it")
            if elite.HELD.intersection(found.units) and way not in elite.TRIED:
                raise UndeliverableError("the game was not seen to train it for another civilization")
            return list(elite.given(found, way))
        return list(elite.taken(found, (n for each in things.values() for n in each)))
    if effect.do == "train" and any(name.startswith("Elite ") for name in things):
        raise UndeliverableError("the data names no research for its Elite form")
    how = "cAttributeEnable" if effect.do == "train" else "cAttributeDisable"
    moved: list[Command] = []
    age = age_of(effect)
    if effect.do == "train" and not catalogue.then:  # An earlier match was given the unit as soon as it began.
        if not (where := catalogue.trained_of(effect.on)):
            raise UndeliverableError("the data names no building that trains it")
        age = max(age, where.age)  # no sooner than its own civilization has it
        moved = list(elite.placed(where, age))
    return moved + [Change(age, "cEnableObject", n, how, 0) for each in things.values() for n in each]


def commands(catalogue: Catalogue, effect: Effect, way: str = "") -> list[Command]:
    """Give what the script does for one effect. `way` is how an Elite form comes, if not as `elite.WAY` says.

    Raises:
        UndeliverableError: nothing gives it yet.
    """
    _refuse_unread(effect)
    if effect.do in ON_THE_MAP:
        if effect != Effect(effect.do):
            raise UndeliverableError("the map changes for everybody, so it takes no target and no number")
        return []
    if effect.team:
        raise UndeliverableError("it is for the whole team, and the allies do not get it yet")
    if effect.do in NUMBERS:
        return _attribute(catalogue, effect)
    if effect.do in ("give", "player_times"):
        return _resource(effect)
    if effect.do in ("techs_cost", "techs_time", "forbid_research"):
        return _research(catalogue, effect)
    if effect.do in ("train", "forbid"):
        return _units(catalogue, effect, way)
    if effect.do == "start_units":
        things = things_of(catalogue, effect.on)
        if "Forage Bush" in things:
            raise UndeliverableError("a bush belongs to nobody, and where to put it is not built")
        return [Gift(age_of(effect), min(things.values())[0], int(effect.value or 0))]
    raise UndeliverableError(f"nothing gives {effect.do} yet")
