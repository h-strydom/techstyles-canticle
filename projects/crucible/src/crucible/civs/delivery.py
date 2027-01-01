"""How an effect can reach another civilization: with a scenario, only with a data mod, or not at all.

Nothing here was seen in the game. "read" means that the scripting documentation names a command for it, mostly one
that the game's own data uses for the same bonus. "guess" means that we have not found the command. The sources and
the limits are in the README of this folder.
"""

from dataclasses import dataclass
from enum import IntEnum

from crucible.civs.model import Effect, Piece


class Way(IntEnum):
    """From the easiest to the one that does not work. A piece has the worst way of its effects."""

    SCRIPT = 1  # A script sets it once, when the match starts.
    TRIGGER = 2  # A trigger or a script rule has to watch for something.
    UNSURE = 3  # No route that we know sets it. A test has to say.
    DATA_MOD = 4
    NOT_AT_ALL = 5


@dataclass(frozen=True)
class Delivery:
    """A way, how we know it and what it rests on."""

    way: Way
    basis: str  # "read", "guess" or "seen".
    why: str


def _script(why: str) -> Delivery:
    return Delivery(Way.SCRIPT, "read", why)


def _trigger(why: str) -> Delivery:
    return Delivery(Way.TRIGGER, "read", why)


def _unsure(why: str) -> Delivery:
    return Delivery(Way.UNSURE, "guess", why)


_ATTRIBUTE = _script("xsEffectAmount changes an attribute of a unit or class for one player")
_RESOURCE = _script("xsEffectAmount changes a player resource that the game reads for this")
_TECHNOLOGY = _script("xsEffectAmount with cModifyTech changes the cost or time of a technology")
_ENABLE = _script("xsEffectAmount enables a unit or building and sets where it is made")
_START = _trigger("a trigger creates it at the start")
_ON_RESEARCH = _trigger("a script rule watches for the research and then changes attributes")

VERBS: dict[str, Delivery] = {
    **dict.fromkeys(("times", "add", "faster"), _ATTRIBUTE),
    **dict.fromkeys(("accuracy", "attack_mul", "bonus_damage", "building_attack_mul"), _ATTRIBUTE),
    **dict.fromkeys(("trample", "warwolf", "no_min_range", "pass_through", "fires_rockets", "housing"), _ATTRIBUTE),
    **dict.fromkeys(("ignore_armour", "damage_taken", "conversion_resist", "no_houses", "pack_speed"), _ATTRIBUTE),
    **dict.fromkeys(("give", "player_times", "market_fee", "gather_mul", "food_held", "heal_range"), _RESOURCE),
    **dict.fromkeys(("trade_extra", "relic_resources", "livestock_safe", "livestock_food", "reveal"), _RESOURCE),
    **dict.fromkeys(("repair_cost", "victory_delay", "enemy_relic_rate", "extra_town_centers"), _RESOURCE),
    **dict.fromkeys(("dropoff_mul", "high_ground_resist"), _RESOURCE),
    **dict.fromkeys(("techs_cost", "techs_time", "techs_cost_all", "gold_to_food"), _TECHNOLOGY),
    **dict.fromkeys(("train", "buildings_available", "units_available", "train_at", "genitour_at_range"), _ENABLE),
    "villagers_to_units": _script("xsEffectAmount with cUpgradeUnit turns one unit into another"),
    "research_opens": _trigger("a rule counts the Villagers and moves the research to the Town Center, open"),
    "research_again": _trigger("a rule sets the research to stack once it is done, then turns the Villagers again"),
    "start_techs": _trigger("a trigger or xsResearchTechnology researches it at the start"),
    "start_units": _START,
    "start_relics": _START,
    "age_up_resources": _trigger("a rule watches the age and then adds resources"),
    "age_up_villagers": _trigger("a rule watches the age and then creates Villagers"),
    "upgrades_earlier": _trigger("a rule watches the age and enables the technology; requirements are skipped"),
    "units_earlier": _trigger("a rule watches the age and enables the unit"),
    "monk_per_tech": _ON_RESEARCH,
    "techs_apply_to": _ON_RESEARCH,
    "tech_effects": _ON_RESEARCH,
    "tech_effect_mul": _ON_RESEARCH,
    "free_relics": _unsure("we know no command that puts a Relic into a building"),
    "free_units": _unsure("the game does it with a function of its own, for its own civilization"),
    "loot": _unsure("the game does it with a resource and a function of its own"),
    "rage": _unsure("the game does it with a function of its own"),
    "work_aura": _unsure("the game does it with a function of its own; an aura task is not tried"),
    "castle_heal": _unsure("needs a new task on a building, which is not tried"),
    "livestock_garrison": _unsure("needs a building that takes animals in, and a new task on it"),
    "no_friendly_fire": _unsure("two earlier observations in Return of Rome disagree about the attribute"),
}

# Whose side income the game has a resource or a finding for, and what that reading is called in the comparison.
ALSO_GATHERED = {
    ("Forager", "wood"): "forager_wood",
    ("Stone Miner", "gold"): "stone_miner_gold",
    ("Lumberjack", "food"): "lumberjack_food",
    ("Lumberjack", "gold"): "lumberjack_gold",
    ("Shepherd", "gold"): "shepherd_gold",
    ("@all_military", "food"): "soldier_food",
}
_SIDE_UNKNOWN = _unsure("we know no resource of the game that does this for all who are named")
_EQUAL_GROUND = Delivery(Way.UNSURE, "guess", "the game has a resource for higher ground, none for level ground")
_GOLD_ON_THE_SIDE = _unsure("the game has the resource for Farmers only")


_POPULATION = _unsure("only setting a negative value is known to work (F-0012), and this multiplies")
_NEW_CLASS = _trigger("a unit without this attack class needs attribute 161 set by a trigger first (F-0011)")


VERBS.update(
    as_game=_script("the commands of the game's own data, sent as they are; no match has shown one"),
    build_bonus=_script("the same attribute commands as the game's own bonus"),
    lasts_longer=_script("a multiplier on a resource of the player"),
    also_gathers=_script("a resource of the player that the game's own bonus sets"),
    comes_free=_trigger("a trigger has to watch and create the unit"),
    strong_together=_unsure("the game does it inside an effect function that nothing is known to set"),
    lingering_damage=_unsure("the game sets attributes that no test has tried from a script"),
)


# Verbs that set a number to a value. No civilization has one: only items do.
_SETTING = {"set": _ATTRIBUTE, "techs_set_time": _TECHNOLOGY}


def of_effect(effect: Effect) -> Delivery:
    """Say how one effect can reach a civilization that does not have it."""
    if effect.equal_ground:
        return _EQUAL_GROUND
    if effect.do == "gather_gold":
        return _RESOURCE if effect.on == ("@farmers",) else _GOLD_ON_THE_SIDE
    if effect.do == "also_gathers":
        known = all((who, what) in ALSO_GATHERED for who in effect.on for what in effect.resources)
        return VERBS[effect.do] if known else _SIDE_UNKNOWN
    found = (
        _POPULATION
        if effect.stat == "population" and effect.do == "times"
        else VERBS.get(effect.do) or _SETTING[effect.do]
    )
    if effect.stat == "attack" and effect.damage_class not in ("", "melee", "pierce"):
        found = _NEW_CLASS
    if effect.team:
        found = Delivery(found.way, found.basis, f"{found.why}, once for each player of the team")
    if effect.from_age and found.way < Way.TRIGGER and effect.do not in ("buildings_available", "units_available"):
        return _trigger(f"{found.why}, when a rule sees the age")
    return found


def of_version(piece: Piece, version: str) -> Delivery:
    """Give the hardest part of one version of a piece."""
    return max((of_effect(each) for each in piece.versions[version]), key=lambda each: each.way)
