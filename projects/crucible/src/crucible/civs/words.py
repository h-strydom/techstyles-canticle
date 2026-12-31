"""Makes the sentence on a card from the effects, in our own words."""

from collections.abc import Callable
from dataclasses import replace

from crucible.civs.load import CLASS, BadDataError, Catalogue
from crucible.civs.model import AGES, Effect, Piece
from crucible.civs.phrases import in_words, number, pct, shots, times_as, totals, value_of

STATS = {
    "work_rate": "work rate",
    "wood_cost": "wood cost",
    "food_cost": "food cost",
    "gold_cost": "gold cost",
    "stone_cost": "stone cost",
    "speed": "movement speed",
    "reload_time": "time between attacks",
    "hit_points": "hit points",
    "range": "range",
    "train_time": "training time",
    "line_of_sight": "line of sight",
    "regeneration": "hit points regained each minute",
    "carry_capacity": "carrying room",
    "projectiles": "projectiles",
    "max_projectiles": "projectiles when full",
    "population": "population used",
    "blast_width": "blast radius",
    "bonus_damage_resistance": "resistance to bonus damage",
    "garrison": "room to garrison",
    "first_storage": "amount held",
    "relic_gold_rate": "gold from Relics",
    "gold": "gold",
    "wood": "wood",
    "food": "food",
    "stone": "stone",
    "farm_food": "food in Farms",
    "population_cap": "population limit",
}


class Words:
    """Turns effects into sentences. It needs the catalogue for the names of our groups."""

    def __init__(self, catalogue: Catalogue) -> None:
        self.catalogue: Catalogue = catalogue

    def names(self, targets: tuple[str, ...]) -> str:
        """Join targets as a reader would say them."""
        return _join(list(dict.fromkeys(self._name(each) for each in targets)))

    def _name(self, target: str) -> str:
        if target.startswith("@"):
            return self.catalogue.groups[target[1:]].name
        return target.removeprefix(CLASS).capitalize() if target.startswith(CLASS) else target

    def card(self, piece: Piece, version: str) -> str:
        """Give the text of one version of a piece, and to whom it is of use."""
        return f"{self.text(piece, version)}{self._of_use(piece, version)}"

    def text(self, piece: Piece, version: str) -> str:
        """Give what one version of a piece does."""
        parts = [self._sentence(effects) for effects in _series(piece.versions[version])]
        text = "; ".join(each[0].upper() + each[1:] for each in _merged(parts))
        text = shots(text)
        if any(each.team for each in piece.versions[version]):
            text = f"For your whole team: {text}"
        elif piece.slot == "team":
            text = f"You and your allies: {text}"
        return f"{piece.technology} ({piece.age.capitalize()} Age). {text}" if piece.technology else text

    def _of_use(self, piece: Piece, version: str) -> str:
        """Say to whom a piece is of use, when most civilizations would get nothing from it."""
        if piece.needs:
            return f". Only for a civilization that has the {piece.needs}."
        effects = piece.versions[version]
        if piece.slot == "unit" or any(each.do in BRINGS for each in effects):
            return ""
        found: set[str] = set()
        for each in effects:
            named = self.targets(each)
            if not named or not all(name in self.catalogue.rare for name in named):
                return ""
            found |= {civ for name in named for civ in self.catalogue.rare[name]}
        if len(found) >= _MOST:
            return ""
        if len(found) <= _NAMED:
            return f". Only of use to {_join(sorted(found))}."
        what = self.names(tuple(dict.fromkeys(name for each in effects for name in (*each.on, *each.technologies))))
        article = "the " if what.endswith("-line") else ""
        return f". Only of use to the {len(found)} civilizations that have {article}{what}."

    def targets(self, effect: Effect) -> set[str]:
        """Give each thing and technology that an effect names, with our lists written out."""

        def spread(names: tuple[str, ...], kind: str) -> set[str]:
            found: set[str] = set()
            for name in names:
                group = self.catalogue.groups.get(name[1:]) if name.startswith("@") else None
                # A list by a rule, such as every building, is what everybody has: it stays unknown here.
                if group and not group.every:
                    found |= set(group.things if kind == "things" else group.technologies)
                else:
                    found.add(name)
            return found

        return (spread(effect.on, "things") - spread(effect.but, "things")) | spread(
            effect.technologies, "technologies"
        )

    def _sentence(self, effects: list[Effect]) -> tuple[str, str, str]:
        """Give who, what and the change of one series of effects, one for each age."""
        first = effects[0]
        who = self.names(first.on)
        if first.but:
            who += f" except {self.names(first.but)}"
        if first.do in _IN_STEPS:
            return "", "", _IN_STEPS[first.do](effects, who) + _ages(effects)
        if len(effects) > 1 and first.do not in _NUMBERS:
            raise BadDataError(f"{first.do} has a value for each age, and no sentence for that.")
        if said := _other_than_usual(first) or in_words(effects, who):
            return who, said[0], f"{said[1]}{_ages(effects)}"
        if first.do == "faster":
            verb = "attack" if first.stat == "reload_time" else "built or trained"
            return who, verb, f"{pct(value_of(first))} faster{_ages(effects)}"
        if first.do == "give":
            return "", "", f"{_given(first)}{_ages(effects)}"
        if first.do in _NUMBERS:
            return who, _stat(first), _NUMBERS[first.do](effects) + _ages(effects)
        return "", "", SPECIAL[first.do](self, first, who) + _ages(effects)


def _given(effect: Effect) -> str:
    """Say what a player gets once."""
    amount = value_of(effect)
    if effect.stat == "population_cap":  # nobody starts with a limit, it is raised
        return f"Population limit {amount:+g}"
    return f"You start with {number(abs(amount))} {'more' if amount >= 0 else 'less'} {STATS[effect.stat]}"


def _stat(effect: Effect) -> str:
    if effect.stat in ("armor", "attack"):
        if effect.damage_class in ("melee", "pierce"):
            return f"{effect.damage_class} {effect.stat}"
        return f"{effect.stat} against {effect.damage_class}"
    return STATS[effect.stat]


def _ages(effects: list[Effect]) -> str:
    if not any(each.from_age for each in effects):
        return ""
    ages = [each.from_age or AGES[0] for each in effects]
    return f" from the {'/'.join(age.capitalize() for age in ages)} Age"


def _percents(effects: list[Effect]) -> str:
    sums = totals(effects, 1.0, lambda total, value: total * value)
    return "/".join(str(round(abs(total - 1) * 100)) for total in sums) + "%"


def _times(effects: list[Effect]) -> str:
    sign = "+" if value_of(effects[0]) >= 1 else "-"
    return sign + _percents(effects)


def _add(effects: list[Effect]) -> str:
    sums = totals(effects, 0.0, lambda total, value: total + value)
    sign = "+" if sums[0] >= 0 else "-"
    return sign + "/".join(number(abs(total)) for total in sums)


def _percents_of(share: float) -> str:
    return f"{round(share * 100)}%"


# The verbs that can have a value for each age.
_IN_STEPS: dict[str, Callable[[list[Effect], str], str]] = {
    "bonus_damage": lambda effects, who: f"{who}: bonus damage +{_percents(effects)}",
    "forbid": lambda _effects, who: f"No {who}",
    "no_woods": lambda _effects, _who: "No trees on the map",
    "techs_cost_all": lambda effects, _who: (
        "All technologies cost " + "/".join(str(round((1 - (each.sets or 1)) * 100)) for each in effects) + "% less"
    ),
}

_NUMBERS: dict[str, Callable[[list[Effect]], str]] = {
    "times": _times,
    "player_times": _times,
    "add": _add,
}


def _join(words: list[str]) -> str:
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}" if words else ""


def _series(effects: tuple[Effect, ...]) -> list[list[Effect]]:
    """Put the effects together that differ only in their age and value."""
    found: dict[Effect, list[Effect]] = {}
    for each in effects:
        found.setdefault(replace(each, value=None, sets=None, from_age=""), []).append(each)
    return [sorted(each, key=lambda e: AGES.index(e.from_age) if e.from_age else 0) for each in found.values()]


def _other_than_usual(effect: Effect) -> tuple[str, str] | None:
    """Give the words for a number that would read badly as "stat: change"."""
    if effect.do == "times" and effect.value == 0 and effect.stat.endswith("_cost"):
        return "pay", f"no {effect.stat.removesuffix('_cost')}"
    if effect.do == "times" and effect.stat == "work_rate" and effect.on == ("@monks",):
        return "heal", f"{_percents_of(value_of(effect) - 1)} faster"
    if effect.stat == "bonus_damage_resistance":
        return "take", f"{_percents_of(value_of(effect))} less bonus damage"
    return None


def _first_of(who: str) -> str:
    """Say "Monastery" where the list of names says "Monasteries"."""
    return f"{who.removesuffix('ies')}y" if who.endswith("ies") else who


def _yours(who: str) -> str:
    return f"all your {who.removeprefix('all ')}" if who.startswith("all ") else f"your {who}"


def _merged(parts: list[tuple[str, str, str]]) -> list[str]:
    """Say "food and gold cost -10%" once instead of twice."""
    found: dict[tuple[str, str], list[str]] = {}
    for who, stat, change in parts:
        found.setdefault((who, change), []).append(stat)
    sentences: list[str] = []
    for (who, change), stats in found.items():
        if not stats[0]:
            sentences.append(change)
            continue
        costs = [each.removesuffix(" cost") for each in stats if each.endswith(" cost")]
        said = f"{_join(costs)} cost" if len(costs) == len(stats) else _join(stats)
        sentences.append(f"{who}: {said} {change}" if who else f"{said[0].upper()}{said[1:]} {change}")
    return sentences


def _technologies(words: Words, effect: Effect) -> str:
    said = words.names(effect.technologies)
    if effect.but_technologies:
        said += f" except {words.names(effect.but_technologies)}"
    return said


def _resources(effect: Effect) -> str:
    return _join(list(effect.resources))


def _cost(words: Words, effect: Effect, _who: str) -> str:
    what = _technologies(words, effect)
    if effect.value == 0:
        return f"{what}: no {_resources(effect) or 'resource'} cost"
    part = f"{_resources(effect)} " if effect.resources else ""
    return f"{what}: {part}cost -{pct(value_of(effect))}"


def _time(words: Words, effect: Effect, _who: str) -> str:
    what = _technologies(words, effect)
    if effect.value == 0:
        return f"{what}: researched at once"
    return f"{what}: research time -{pct(value_of(effect))}"


def _plural(count: float, one: str) -> str:
    return f"{number(count)} {one}" + ("" if count == 1 else "s")


def _high_ground(_words: Words, effect: Effect, _who: str) -> str:
    where = "level with or above the attacker" if effect.equal_ground else "above the attacker"
    return f"Your units and buildings take {round(value_of(effect) * 100)}% less damage when they stand {where}"


def _market(_words: Words, effect: Effect, _who: str) -> str:
    if effect.sets is not None:
        return f"Your Market fee is {round(effect.sets * 100)}%"
    return f"Your Market fee is multiplied by {number(effect.times or 1)}"


def _housing(_words: Words, effect: Effect, who: str) -> str:
    tail = "population" if effect.total else "more population"
    return f"{who}: room for {number(value_of(effect))} {tail}"


def _much(effect: Effect) -> str:
    return "" if effect.value == 1 else ", twice as much"


def _built(_words: Words, effect: Effect, who: str) -> str:
    return f"{who}: each one that you build brings {number(value_of(effect))} {_resources(effect)}"


def _also(_words: Words, effect: Effect, who: str) -> str:
    if effect.on == ("@all_military",):  # A soldier has no work to do on the side.
        return f"{who}: bring in a little {_resources(effect)} over time"
    return f"{who}: also gather a little {_resources(effect)} as they work"


def _lasts(words: Words, effect: Effect, who: str) -> str:
    if effect.times:
        return f"{_lasts(words, replace(effect, times=None), who)}, and are gathered more slowly to match"
    if who:
        return f"{who}: last {pct(value_of(effect))} longer"
    what = "resources" if len(effect.resources) > 1 else f"{_resources(effect)} sources"
    return f"Your {what} last {pct(value_of(effect))} longer"


def _comes_free(words: Words, effect: Effect, who: str) -> str:
    count = number(value_of(effect))
    if effect.technologies:
        return f"{who}: you get {count} free for each of the {_technologies(words, effect)} that you research"
    if effect.stat == "new":
        return f"{who}: {count} come with each new {words.names(effect.at)}"
    return f"{who}: {count} appear at each {words.names(effect.at)} that you have"


def _friendly_fire(_words: Words, effect: Effect, who: str) -> str:
    if effect.value == 1:
        return f"{who}: never hurt your own side"
    return f"{who}: hurt your own side {_percents_of(value_of(effect))} less"


# Verbs that give the thing themselves, so that everybody can use them.
BRINGS = (
    "train",
    "buildings_available",
    "units_available",
    "train_at",
    "comes_free",
    "start_units",
    "genitour_at_range",
)
_MOST = 28  # Half of the civilizations.
_NAMED = 5  # Up to here the civilizations are named.
_ENEMY = 2  # The value of "reveal" for what is not one's own.


def _reveal(_words: Words, effect: Effect, who: str) -> str:
    whose = "the enemy's" if effect.value == _ENEMY else "every"
    return f"You see {whose} {who} on your map from the start"


def _start(_words: Words, effect: Effect, who: str) -> str:
    return f"You start with {number(value_of(effect))} extra: {who}"


type Sentence = Callable[[Words, Effect, str], str]


# Each verb that is not a plain number. `who` is what `on` names.
SPECIAL: dict[str, Sentence] = {
    "dropoff_mul": lambda _w, e, who: f"{who}: deliver {pct(value_of(e))} more {_resources(e) or 'of every resource'}",
    "rage": lambda _w, e, who: (
        f"{who}: hit harder as they lose hit points" + ("" if e.value == 1 else ", twice as strongly")
    ),
    "extra_town_centers": lambda _w, e, _who: (
        "You can build as many Town Centers as you like"
        if e.value is None
        else f"You can build {number(e.value)} more Town Center"
    ),
    "free_units": lambda _w, e, who: f"Each player trains {number(value_of(e))} free {who} for each Castle",
    "train": lambda _w, _e, who: f"You can train: {who}",
    "techs_cost": _cost,
    "techs_time": _time,
    "start_units": _start,
    "start_relics": lambda _w, e, _who: f"You start with {_plural(value_of(e), 'Relic')}",
    "start_techs": lambda w, e, _who: f"You start with {_technologies(w, e)} researched",
    "upgrades_earlier": lambda w, e, _who: f"{_technologies(w, e)}: open one age early",
    "units_earlier": lambda _w, _e, who: f"{who}: open one age early",
    "buildings_available": lambda _w, _e, who: f"You can build: {who}",
    "units_available": lambda w, e, who: f"{who}: trained at {w.names(e.at)}",
    "genitour_at_range": lambda w, e, who: f"{who}: trained at {w.names(e.at)}",
    "train_at": lambda w, e, who: f"{who}: also trained at {w.names(e.at)}",
    "age_up_resources": lambda _w, e, _who: f"Each new age brings {number(value_of(e))} {_resources(e)}",
    "age_up_villagers": lambda _w, e, _who: (
        f"Each new age brings {_plural(value_of(e), 'Villager')} from your Town Centers"
    ),
    "tech_effects": lambda w, e, _who: f"{_technologies(w, e)}: effects +{pct(value_of(e))}",
    "tech_effect_mul": lambda w, e, _who: f"{_technologies(w, e)}: effect times {number(value_of(e))}",
    "techs_apply_to": lambda w, e, who: (
        f"{who}: also gain from {_technologies(w, e)}" + ("" if e.value == 1 else f", {number(value_of(e))} times over")
    ),
    "gold_to_food": lambda w, e, who: f"{who} and {_technologies(w, e)}: food instead of gold",
    "free_relics": lambda _w, e, who: f"Your first {_first_of(who)} holds {_plural(value_of(e), 'free Relic')}",
    "monk_per_tech": lambda _w, e, who: f"{who}: +{number(value_of(e))} {STATS[e.stat]} for each Monastery technology",
    "conversion_resist": lambda _w, e, who: f"{who}: harder to convert{_much(e)}",
    "build_bonus": _built,
    "lasts_longer": _lasts,
    "also_gathers": _also,
    "comes_free": _comes_free,
    "strong_together": lambda _w, e, who: f"{who}: more {STATS[e.stat]} when they stand together{_much(e)}",
    "lingering_damage": lambda _w, e, who: f"{who}: their hits keep doing harm for a while{_much(e)}",
    "trade_extra": lambda _w, e, who: f"{who}: also bring {round(value_of(e) * 100)}% as {_resources(e)}",
    "relic_resources": lambda _w, e, _who: f"Your Relics also give {_resources(e)}",
    "gather_gold": lambda _w, _e, who: f"{who}: also earn a little gold as they work",
    "gather_mul": lambda _w, e, _who: f"Your {_resources(e)} comes in {pct(value_of(e))} faster",
    "food_held": lambda _w, e, who: f"{who}: hold {pct(value_of(e))} more food",
    "market_fee": _market,
    "livestock_safe": lambda _w, e, _who: (
        "Your Livestock cannot be taken" + (" while your units see it" if e.value == 1 else "")
    ),
    "livestock_food": lambda _w, e, _who: f"Your Livestock gives {pct(value_of(e))} more food",
    "livestock_garrison": lambda _w, e, who: f"Livestock inside {who} makes {_resources(e) or 'food'}",
    "housing": _housing,
    "no_houses": lambda _w, _e, _who: "You need no Houses",
    "attack_mul": lambda _w, e, who: f"{who}: attack +{pct(value_of(e))}",
    "building_attack_mul": lambda _w, e, who: f"{who}: attack against buildings +{pct(value_of(e))}",
    "accuracy": lambda _w, e, who: (
        f"{who}: aim better at small or moving targets" if e.value == 1 else f"{who}: accuracy +{pct(value_of(e))}"
    ),
    "trample": lambda _w, _e, who: f"{who}: also hurt enemies next to their target",
    "warwolf": lambda _w, _e, who: f"{who}: hit an area and miss less",
    "no_min_range": lambda _w, _e, who: f"{who}: no shortest range",
    "heal_range": lambda _w, e, who: f"{who}: heal from {times_as(value_of(e))} as far",
    "pass_through": lambda _w, e, who: (
        f"{who}: shots go on through their target"
        + ("" if e.value == 1 else f" with {round(value_of(e) * 100)}% of the damage")
    ),
    "fires_rockets": lambda _w, _e, who: f"{who}: fire rockets",
    "ignore_armour": lambda _w, _e, who: f"{who}: attacks pass through armor",
    "damage_taken": lambda w, e, who: f"{who}: take {number(abs(value_of(e)))} less damage from {w.names(e.source)}",
    "no_friendly_fire": _friendly_fire,
    "high_ground_resist": _high_ground,
    "repair_cost": lambda _w, e, who: f"{who}: repairs cost -{pct(value_of(e))}",
    "castle_heal": lambda w, e, who: f"{w.names(e.by)} heal {_yours(who)} nearby",
    "work_aura": lambda _w, e, who: f"Villagers within {e.within} tiles of your {who} work {pct(value_of(e))} faster",
    "loot": lambda _w, e, who: f"You gain {round(value_of(e) * 100)}% of the cost of each of these you destroy: {who}",
    "villagers_to_units": lambda _w, _e, who: f"All your Villagers turn into {who}",
    "reveal": _reveal,
    "enemy_relic_rate": lambda _w, e, _who: (
        "Enemy Relics give nothing" if e.value == 0 else f"Enemy Relics give {pct(value_of(e))} less"
    ),
    "victory_delay": lambda _w, e, _who: f"Wonder and Relic victories take {number(value_of(e))} years longer",
    "pack_speed": lambda _w, e, who: f"{who}: pack and unpack {number(value_of(e))} times as fast",
}
