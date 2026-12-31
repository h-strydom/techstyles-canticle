"""Turns one effect into what the script does for one player. What nothing here does, a battle does not give.

The names starting with "c" are constants of XS, from https://ugc.aoe2.rocks/general/xs/constants/constants/, and the
functions from https://ugc.aoe2.rocks/general/xs/functions/functions/. None of it was yet seen in AoE2 DE.
"""

from collections.abc import Iterable
from dataclasses import asdict, replace
from typing import cast

from crucible.civs.delivery import Way, of_effect
from crucible.civs.load import CLASS, Catalogue
from crucible.civs.model import AGES, Effect
from crucible.civs.official import ATTRIBUTES, DAMAGE_CLASSES, PLAYER_RESOURCES
from crucible.give import elite
from crucible.give.later import elites
from crucible.give.model import Change, Command, Gift, Lasting

NUMBERS = ("times", "add", "faster", "set")
COSTS = ("Food", "Wood", "Stone", "Gold")  # In the order of the game's resource numbers.
_DAMAGE_PER_CLASS = 256  # The game's data packs a class and an amount into one value.
_ARMED = ("melee", "pierce")  # For others a unit may first need the class (F-0011).
# Player resources that have a value without any bonus. The bonus to the population limit is 0 for all but Goths.
_HAS_A_VALUE = (
    "farm_food",
    "relic_gold_rate",
    "gold_yield",
    "stone_yield",
    "wood_yield",
    "food_yield",
    "livestock_yield",
)
# A factor that stands at 0 for "none" until a bonus sets it, as the Byzantine team bonus sets how fast Monks heal.
_FROM_ONE = ("monk_heal",)
RAISE = "cRaiseResource"  # ours: set the resource to the value where it is below it
_CARRIED = "all buildings"  # An attack class that is added only to units that the data says have it (F-0011).
# What the script does nothing for: the map gives the first when it is drawn and the scenario the others.
ELSEWHERE = ("no_woods", "start_age", "relics_at_home", "relic_in_monastery")
_UNITS = ("train", "forbid", "keep_off", "gold_only", "gold_into", "elite")  # what names units and buildings
_NO_VALUE = (*_UNITS, "forbid_research", "no_elite", "no_woods")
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
    known = _USED | {"value", "from_age", "team", "uncapped"}  # "team" has a refusal of its own
    fields = cast("dict[str, object]", asdict(effect))
    extra = sorted(name for name, value in fields.items() if name not in known and value)
    if extra:
        raise UndeliverableError(f"it says {', '.join(extra)}, which nothing reads yet")
    if effect.value is None and effect.do not in (*_NO_VALUE, "as_game"):
        raise UndeliverableError("it has no value")


def _attribute(catalogue: Catalogue, effect: Effect) -> list[Command]:
    delivery = of_effect(replace(effect, do="add") if effect.do == "set" else effect)  # one command of the script
    if effect.stat not in ATTRIBUTES or (delivery.way >= Way.UNSURE):
        raise UndeliverableError(f"we know no command for {effect.stat}: {delivery.why}")
    if effect.stat == "work_rate" and effect.on == ("@monks",):
        raise UndeliverableError("how fast Monks heal is not a work rate")
    value = effect.value or 0.0
    if effect.do == "faster":
        value = 1 / value
    if effect.stat in ("armor", "attack"):
        value = _packed(catalogue, effect, value)
    how = {"add": "cAddAttribute", "set": "cSetAttribute"}.get(effect.do, "cMulAttribute")
    return [
        Change(age_of(effect), how, number, str(ATTRIBUTES[effect.stat]), value)
        for number in numbers_of(catalogue, effect)
    ]


def _takes(catalogue: Catalogue, effect: Effect) -> bool:
    """Say whether an armour or attack of this class can be added to all that an effect reaches."""
    if effect.damage_class in _ARMED:
        return True
    if effect.stat != "attack" or effect.damage_class != _CARRIED:
        return False
    without = catalogue.lacks.get(f"{ATTRIBUTES[effect.stat]}:{DAMAGE_CLASSES[effect.damage_class]}")
    return without is not None and not set(without) & set(numbers_of(catalogue, effect))


def _packed(catalogue: Catalogue, effect: Effect, value: float) -> float:
    """Pack a class and an amount into one value, as the game's data does. A factor is named in hundredths."""
    factor = effect.stat == "attack" and effect.do == "times" and effect.damage_class in _ARMED
    if not (factor or (effect.do == "add" and _takes(catalogue, effect))):
        raise UndeliverableError(f"{effect.do} {effect.stat} against {effect.damage_class} is not built")
    packed = DAMAGE_CLASSES[effect.damage_class] * _DAMAGE_PER_CLASS + abs(round(value * 100) if factor else value)
    return packed if value >= 0 else -packed


def _resource(effect: Effect) -> list[Command]:
    if effect.stat not in PLAYER_RESOURCES:
        raise UndeliverableError(f"we know no player resource for {effect.stat}")
    number = PLAYER_RESOURCES[effect.stat]
    if effect.do == "player_times" and effect.stat not in (*_HAS_A_VALUE, *_FROM_ONE):
        raise UndeliverableError(f"{effect.stat} is nothing until something is added, so a factor does nothing")
    how, what = {
        "give": ("cModResource", "cAttributeAdd"),
        "player_set": ("cModResource", "cAttributeSet"),
        "player_times": ("cMulResource", "0"),
    }[effect.do]
    change = Change(age_of(effect), how, number, what, effect.value or 0.0)
    if effect.stat in _FROM_ONE and effect.do != "player_set":
        return [Change(age_of(effect), RAISE, number, "cAttributeSet", 1.0), change]
    if effect.stat == "market_fee" and effect.do == "player_set" and not effect.value:
        return [change, Lasting(age_of(effect), number, "nothing")]  # so that no later research brings a fee back
    return [change]


def _research(catalogue: Catalogue, effect: Effect) -> list[Command]:
    if effect.do == "no_elite":
        return [Change(0, "cDisableTech", elites()[name], "0", 0) for name in effect.on]
    if effect.do == "forbid_research":
        return [Change(0, "cDisableTech", n, "0", 0) for n in technologies_of(catalogue, effect)]
    if effect.do in ("techs_time", "techs_set_time", "techs_add_time"):
        times = {"techs_time": "cAttrMulTime", "techs_set_time": "cAttrSetTime", "techs_add_time": "cAttrAddTime"}
        whats = [times[effect.do]]
    else:
        how = "Add" if effect.do == "techs_add" else "Mul"
        costs = [each.title() for each in effect.resources] or list(COSTS)
        whats = [f"cAttr{how}{each}Cost" for each in costs]
    return [
        Change(age_of(effect), "cModifyTech", number, what, effect.value or 0.0)
        for number in technologies_of(catalogue, effect)
        for what in whats
    ]


def _units(catalogue: Catalogue, effect: Effect, way: str) -> list[Command]:
    skipped = things_of(catalogue, effect.but)
    things = {name: found for name, found in things_of(catalogue, effect.on).items() if name not in skipped}
    if effect.do in ("keep_off", "gold_only", "gold_into"):
        how = {"keep_off": "off", "gold_only": "gold", "gold_into": "no_gold"}[effect.do]
        return [Lasting(age_of(effect), n, how) for each in things.values() for n in each]
    if effect.do in ("train", "forbid") and (found := catalogue.elite_of(effect.on)):
        if effect.do == "train":
            if found.at != elite.CASTLE:
                raise UndeliverableError("only a Castle is known to have a free button for it")
            if elite.HELD.intersection(found.units) and way not in elite.TRIED:
                raise UndeliverableError("the game was not seen to train it for another civilization")
            return list(elite.given(found, way))
        return list(elite.taken(found, (n for each in things.values() for n in each)))
    if effect.do == "train" and any(name.startswith("Elite ") for name in things):
        raise UndeliverableError("the data names no research for its Elite form")
    how = "cAttributeEnable" if effect.do in ("train", "elite") else "cAttributeDisable"
    moved: list[Command] = []
    age = age_of(effect)
    if effect.do == "train" and not catalogue.then:  # An earlier match was given the unit as soon as it began.
        if not (where := catalogue.trained_of(effect.on)):
            raise UndeliverableError("the data names no building that trains it")
        age = max(age, where.age)  # no sooner than its own civilization has it
        moved = list(elite.placed(where, age))
    return moved + [Change(age, "cEnableObject", n, how, 0) for each in things.values() for n in each]


def _as_game(catalogue: Catalogue, effect: Effect) -> list[Command]:
    if effect.stat not in catalogue.borrowed:
        raise UndeliverableError(f"the data has no commands for {effect.stat}")
    return [*borrowed_changes(effect, catalogue.borrowed[effect.stat].commands)]


def borrowed_changes(effect: Effect, lines: Iterable[tuple[int, str, int, str, float]]) -> list[Change]:
    """Give lines of the game's data as changes, none before the age of the effect."""
    return [Change(max(age, age_of(effect)), how, target, what, value) for age, how, target, what, value in lines]


def commands(catalogue: Catalogue, effect: Effect, way: str = "") -> list[Command]:
    """Give what the script does for one effect. `way` is how an Elite form comes, if not as `elite.WAY` says.

    Raises:
        UndeliverableError: nothing gives it yet.
    """
    _refuse_unread(effect)
    if effect.do in ELSEWHERE:
        if effect.do == "no_woods" and effect != Effect(effect.do):
            raise UndeliverableError("the map changes for everybody, so it takes no target and no number")
        return []
    if effect.uncapped:
        found = commands(catalogue, replace(effect, uncapped=False), way)
        return [replace(each, uncapped=True) if isinstance(each, Change) else each for each in found]
    if effect.team:
        return _for_the_team(catalogue, replace(effect, team=False), way)
    return _for_one(catalogue, effect, way)


def _for_one(catalogue: Catalogue, effect: Effect, way: str) -> list[Command]:
    if effect.do in NUMBERS:
        return _attribute(catalogue, effect)
    if effect.do in ("give", "player_times", "player_set"):
        return _resource(effect)
    if effect.do in (
        "techs_cost",
        "techs_time",
        "techs_set_time",
        "techs_add",
        "techs_add_time",
        "forbid_research",
        "no_elite",
    ):
        return _research(catalogue, effect)
    if effect.do in _UNITS:
        return _units(catalogue, effect, way)
    return _others(catalogue, effect)


def _for_the_team(catalogue: Catalogue, effect: Effect, way: str) -> list[Command]:
    found = commands(catalogue, effect, way)
    changes = [replace(each, shared=True) for each in found if isinstance(each, Change)]
    if len(changes) != len(found):
        raise UndeliverableError("units that come to every ally are not built")
    return [*changes]


def _others(catalogue: Catalogue, effect: Effect) -> list[Command]:
    if effect.do == "as_game":
        return _as_game(catalogue, effect)
    if effect.do == "start_units":
        things = things_of(catalogue, effect.on)
        if "Forage Bush" in things:
            raise UndeliverableError("a bush belongs to nobody, and where to put it is not built")
        return [Gift(age_of(effect), min(things.values())[0], int(effect.value or 0))]
    raise UndeliverableError(f"nothing gives {effect.do} yet")
