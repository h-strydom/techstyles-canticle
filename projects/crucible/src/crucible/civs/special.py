"""The verbs that are not a plain number, each as the parts of a card."""

from collections.abc import Callable
from dataclasses import replace
from typing import Protocol

from crucible.civs.model import Effect
from crucible.civs.parts import Part, join
from crucible.civs.phrases import number, pct, percent, plural, value_of


class Words(Protocol):
    """What a verb asks of the words of the cards."""

    def names(self, targets: tuple[str, ...], *, one: bool = False) -> str: ...

    def stat(self, effect: Effect) -> str: ...

    def technologies(self, names: tuple[str, ...]) -> str: ...


_ENEMY = 2  # The value of "reveal" for what is not one's own.

# `who` is what `on` names.
type Sentence = Callable[[Words, Effect, str], Part]


def _technologies(words: Words, effect: Effect) -> str:
    said = words.technologies(effect.technologies)
    if effect.but_technologies:
        said += f" except {words.technologies(effect.but_technologies)}"
    return said


def _resources(effect: Effect) -> str:
    return join(list(effect.resources))


_SEVERAL = {
    "Archer": "Archers",
    "Forage Bush": "Forage Bushes",
    "Serjeant": "Serjeants",
    "Skirmisher": "Skirmishers",
    "Spearman": "Spearmen",
}


def at_start(effect: Effect, words: Words) -> str:
    """Name one of them where only one comes."""
    one = value_of(effect) == 1
    said = words.names(effect.on, one=one)
    if one:
        return "Villager" if said == "Villagers" else said
    return _SEVERAL.get(said, said)


def _single(who: str) -> str:
    """Say "Monastery" where the list of names says "Monasteries"."""
    return f"{who.removesuffix('ies')}y" if who.endswith("ies") else who


def _yours(who: str) -> str:
    return f"all your {who.removeprefix('all ')}" if who.startswith("all ") else f"your {who}"


def _times(effect: Effect) -> str:
    """Give the number where there is one: a value of 1 only says that the thing is there."""
    return "" if effect.value == 1 else f"{number(value_of(effect))}x"


def _cost(words: Words, effect: Effect, _who: str) -> Part:
    what = f"{_resources(effect)} research cost" if effect.resources else "research cost"
    change = "no" if effect.value == 0 else f"-{pct(value_of(effect))}"
    return Part(change, what, _technologies(words, effect))


def _time(words: Words, effect: Effect, _who: str) -> Part:
    if effect.value == 0:
        return Part("", "instant research", _technologies(words, effect))
    # The data holds the time; the card says the speed, as for every research.
    return Part(percent([1 / value_of(effect)]), "research speed", _technologies(words, effect))


def _high_ground(_words: Words, effect: Effect, _who: str) -> Part:
    where = "level or higher ground" if effect.equal_ground else "higher ground"
    return Part(f"-{round(value_of(effect) * 100)}%", f"damage taken on {where}", "your units and buildings")


def _market(_words: Words, effect: Effect, _who: str) -> Part:
    if effect.sets is not None:
        return Part(f"{round(effect.sets * 100)}%", "Market fee")
    return Part(percent([effect.times or 1]), "Market fee")


def _housing(_words: Words, effect: Effect, who: str) -> Part:
    count = number(value_of(effect))
    return Part(count if effect.total else f"+{count}", "population room", who)


def _built(_words: Words, effect: Effect, who: str) -> Part:
    return Part(f"+{number(value_of(effect))}", f"{_resources(effect)} for each one you build", who)


def _also(_words: Words, effect: Effect, who: str) -> Part:
    if effect.on == ("@all_military",):  # A soldier has no work to do on the side.
        return Part("", f"slow {_resources(effect)} income", who)
    return Part("", f"a little {_resources(effect)} from work", who)


def _lasts(words: Words, effect: Effect, who: str) -> Part:
    if effect.times:
        return replace(_lasts(words, replace(effect, times=None), who), note="gathered slower to match")
    sources = "resources" if len(effect.resources) > 1 else f"{_resources(effect)} sources"
    return Part(f"+{pct(value_of(effect))}", "lasting time", who or f"your {sources}")


def _comes_free(words: Words, effect: Effect, _who: str) -> Part:
    change, what = f"+{number(value_of(effect))}", f"free {at_start(effect, words)}"
    if effect.technologies:
        return Part(change, f"{what} per research", _technologies(words, effect))
    if effect.stat == "new":
        return Part(change, f"{what} with each new {words.names(effect.at, one=True)}")
    return Part(change, f"{what} at each {words.names(effect.at, one=True)} you have")


def _friendly_fire(_words: Words, effect: Effect, who: str) -> Part:
    change = "no" if effect.value == 1 else f"-{round(value_of(effect) * 100)}%"
    return Part(change, "friendly fire", who)


def _reveal(words: Words, effect: Effect, _who: str) -> Part:
    whose = "the enemy's" if effect.value == _ENEMY else "every"
    return Part("", "visible from the start", f"{whose} {words.names(effect.on, one=True)}")


def _extra_town_centers(_words: Words, effect: Effect, _who: str) -> Part:
    if effect.value is None:
        return Part("no", "limit on Town Centers")
    return Part(f"+{number(effect.value)}", f"{plural(effect.value, 'Town Center')} allowed")


def _rage(_words: Words, effect: Effect, who: str) -> Part:
    return Part(_times(effect), "rising attack as hit points drop", who)


def _enemy_relics(_words: Words, effect: Effect, _who: str) -> Part:
    change = "no" if effect.value == 0 else f"-{pct(value_of(effect))}"
    return Part(change, "gold from enemy Relics")


SPECIAL: dict[str, Sentence] = {
    "dropoff_mul": lambda _w, e, who: Part(f"+{pct(value_of(e))}", f"{_resources(e) or 'resources'} per drop-off", who),
    "rage": _rage,
    "extra_town_centers": _extra_town_centers,
    "free_units": lambda w, e, _who: Part(
        f"+{number(value_of(e))}", f"free {at_start(e, w)} per Castle", "each player"
    ),
    "train": lambda _w, _e, who: Part("", "can be trained", who),
    "techs_cost": _cost,
    "techs_time": _time,
    "start_units": lambda w, e, _who: Part(f"+{number(value_of(e))}", f"starting {at_start(e, w)}"),
    "start_relics": lambda _w, e, _who: Part(f"+{number(value_of(e))}", f"starting {plural(value_of(e), 'Relic')}"),
    "start_techs": lambda w, e, _who: Part("", "researched at the start", _technologies(w, e)),
    "upgrades_earlier": lambda w, e, _who: Part("", "research 1 age earlier", _technologies(w, e)),
    "units_earlier": lambda _w, _e, who: Part("1 age", "earlier", who),
    "buildings_available": lambda _w, _e, who: Part("", "can be built", who),
    "units_available": lambda w, e, who: Part("", f"trained at {w.names(e.at)}", who),
    "genitour_at_range": lambda w, e, who: Part("", f"trained at {w.names(e.at)}", who),
    "train_at": lambda w, e, who: Part("", f"also trained at {w.names(e.at)}", who),
    "age_up_resources": lambda _w, e, _who: Part(f"+{number(value_of(e))}", _resources(e), note="at each new age"),
    "age_up_villagers": lambda _w, e, _who: Part(
        f"+{number(value_of(e))}", plural(value_of(e), "Villager"), note="at each new age from your Town Centers"
    ),
    "tech_effects": lambda w, e, _who: Part(f"+{pct(value_of(e))}", "effect of research", _technologies(w, e)),
    "tech_effect_mul": lambda w, e, _who: Part(percent([value_of(e)]), "effect of research", _technologies(w, e)),
    "techs_apply_to": lambda w, e, who: Part(_times(e), f"research of {_technologies(w, e)} also applies", who),
    "gold_to_food": lambda w, e, who: Part(
        "", "food instead of gold cost and research cost", f"{who} and {_technologies(w, e)}"
    ),
    "free_relics": lambda w, e, _who: Part(
        f"+{number(value_of(e))}",
        f"free {plural(value_of(e), 'Relic')}",
        f"your first {_single(w.names(e.on, one=True))}",
    ),
    "monk_per_tech": lambda w, e, who: Part(f"+{number(value_of(e))}", f"{w.stat(e)} per Monastery technology", who),
    "conversion_resist": lambda _w, e, who: Part(_times(e), "conversion resistance", who),
    "build_bonus": _built,
    "lasts_longer": _lasts,
    "also_gathers": _also,
    "comes_free": _comes_free,
    "strong_together": lambda w, e, who: Part(_times(e), f"extra {w.stat(e)} in a group", who),
    "lingering_damage": lambda _w, e, who: Part(_times(e), "lasting damage from hits", who),
    "trade_extra": lambda _w, e, who: Part(f"+{round(value_of(e) * 100)}%", f"{_resources(e)} from trade gold", who),
    "relic_resources": lambda _w, e, _who: Part("", f"{_resources(e)} from your Relics"),
    "gather_gold": lambda _w, _e, who: Part("", "a little gold from work", who),
    "gather_mul": lambda _w, e, _who: Part(f"+{pct(value_of(e))}", f"{_resources(e)} gather rate"),
    "food_held": lambda _w, e, who: Part(f"+{pct(value_of(e))}", "food held", who),
    "market_fee": _market,
    "livestock_safe": lambda _w, e, _who: Part(
        "", "your Livestock cannot be taken", note="while your units see it" if e.value == 1 else ""
    ),
    "livestock_food": lambda _w, e, _who: Part(f"+{pct(value_of(e))}", "food from your Livestock"),
    "livestock_garrison": lambda _w, e, who: Part("", f"{_resources(e) or 'food'} from Livestock inside", who),
    "housing": _housing,
    "no_houses": lambda _w, _e, _who: Part("no", "need for Houses"),
    "attack_mul": lambda _w, e, who: Part(f"+{pct(value_of(e))}", "attack", who),
    "building_attack_mul": lambda _w, e, who: Part(f"+{pct(value_of(e))}", "attack against buildings", who),
    "accuracy": lambda _w, e, who: (
        Part("", "better aim at small or moving targets", who)
        if e.value == 1
        else Part(f"+{pct(value_of(e))}", "accuracy", who)
    ),
    "trample": lambda _w, _e, who: Part("", "area damage", who),
    "warwolf": lambda _w, _e, who: Part("", "area damage and better accuracy", who),
    "no_min_range": lambda _w, _e, who: Part("no", "minimum range", who),
    "heal_range": lambda _w, e, who: Part(percent([value_of(e)]), "healing range", who),
    "pass_through": lambda _w, e, who: Part(
        "",
        "shots pass through targets",
        who,
        "" if e.value == 1 else f"{round(value_of(e) * 100)}% damage",
    ),
    "fires_rockets": lambda _w, _e, who: Part("", "rocket ammunition", who),
    "ignore_armour": lambda _w, _e, who: Part("", "attacks ignore armour", who),
    "damage_taken": lambda w, e, who: Part(
        f"-{number(abs(value_of(e)))}", f"damage taken from {w.names(e.source)}", who
    ),
    "no_friendly_fire": _friendly_fire,
    "high_ground_resist": _high_ground,
    "repair_cost": lambda _w, e, who: Part(f"-{pct(value_of(e))}", "repair cost", who),
    "castle_heal": lambda w, e, who: Part("", f"healing near your {w.names(e.by)}", _yours(who)),
    "work_aura": lambda _w, e, who: Part(
        f"+{pct(value_of(e))}", "work speed", f"Villagers within {e.within} tiles of your {who}"
    ),
    "loot": lambda _w, e, who: Part(f"+{round(value_of(e) * 100)}%", "of the cost as loot", f"{who} you destroy"),
    "research_opens": lambda w, e, _who: Part(
        number(value_of(e)), "Villagers open research at Town Centers in any age", _technologies(w, e)
    ),
    "research_again": lambda w, e, _who: Part(
        "no", "limit on researching again, at full price each time", _technologies(w, e)
    ),
    "villagers_to_units": lambda _w, _e, who: Part("", f"all your Villagers become {who}"),
    "reveal": _reveal,
    "enemy_relic_rate": _enemy_relics,
    "victory_delay": lambda _w, e, _who: Part(f"+{number(value_of(e))} years", "to Wonder and Relic victories"),
    "pack_speed": lambda _w, e, who: Part(percent([value_of(e)]), "pack and unpack speed", who),
}
