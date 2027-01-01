"""Makes the sentence on a card from the effects, in our own words."""

from collections.abc import Callable
from dataclasses import replace

from crucible.civs.kinds import Kinds
from crucible.civs.load import CLASS, BadDataError, Catalogue
from crucible.civs.model import AGES, Effect, Piece
from crucible.civs.parts import TEAM, Part, join, merged
from crucible.civs.phrases import in_words, percent, signed, totals, value_of
from crucible.civs.special import SPECIAL

STATS = {
    "work_rate": "work speed",
    "wood_cost": "wood cost",
    "food_cost": "food cost",
    "gold_cost": "gold cost",
    "stone_cost": "stone cost",
    "speed": "movement speed",
    "reload_time": "attack speed",
    "hit_points": "hit points",
    "range": "range",
    "train_time": "training speed",
    "line_of_sight": "line of sight",
    "regeneration": "hit points per minute",
    "carry_capacity": "carry capacity",
    "projectiles": "projectiles",
    "max_projectiles": "projectiles when full",
    "population": "population used",
    "blast_width": "blast radius",
    "bonus_damage_resistance": "resistance to bonus damage",
    "garrison": "garrison space",
    "first_storage": "amount held",
    "relic_gold_rate": "gold from Relics",
    "gold": "gold",
    "wood": "wood",
    "food": "food",
    "stone": "stone",
    "farm_food": "food in Farms",
    "population_cap": "population limit",
}


# The names that stand for many, where a single one of them is written for all.
_PLURALS = {
    name: f"{name}s"
    for name in (
        "Archery Range",
        "Blacksmith",
        "Bombard Tower",
        "Builder",
        "Castle",
        "Dock",
        "Donjon",
        "Farm",
        "Farmer",
        "Fish Trap",
        "Fishing Ship",
        "Folwark",
        "Forager",
        "Gold Miner",
        "Guard Tower",
        "Harbor",
        "House",
        "Hunter",
        "Keep",
        "Krepost",
        "Lumber Camp",
        "Lumberjack",
        "Market",
        "Mill",
        "Mining Camp",
        "Mule Cart",
        "Outpost",
        "Repairer",
        "Settlement",
        "Shepherd",
        "Siege Workshop",
        "Stable",
        "Stone Miner",
        "Town Center",
        "Trade Cart",
        "Trade Cog",
        "Transport Ship",
        "Watch Tower",
    )
} | {
    "Fisherman": "Fishermen",
    "Fortified Church": "Fortified Churches",
    "Monastery": "Monasteries",
    "University": "Universities",
}


class Words:
    """Turns effects into sentences. It needs the catalogue for the names of our groups."""

    def __init__(self, catalogue: Catalogue) -> None:
        self.catalogue: Catalogue = catalogue
        self._kinds: Kinds = Kinds(catalogue.groups)

    def names(self, targets: tuple[str, ...], *, one: bool = False) -> str:
        """Join targets as a reader would say them, each in the plural unless `one` is meant."""
        found = dict.fromkeys(name for each in targets for name in self._name(each, one=one))
        for male in [name for name in found if name.endswith(" (Male)")]:
            both = male.removesuffix(" (Male)")
            if f"{both} (Female)" in found:  # the two are one unit to a player
                del found[male], found[f"{both} (Female)"]
                found[both if one or both != "Villager" else "Villagers"] = None
        # The Elite form goes with its unit.
        return join([name for name in found if name.removeprefix("Elite ") == name or name[6:] not in found])

    def _name(self, target: str, *, one: bool) -> tuple[str, ...]:
        if target.startswith("@"):
            return self.catalogue.groups[target[1:]].names
        if target.startswith(CLASS):
            said = target.removeprefix(CLASS).capitalize()
            return (f"{said}s" if said.endswith("animal") and not one else said,)
        return (target if one else _PLURALS.get(target, target),)

    def technologies(self, names: tuple[str, ...]) -> str:
        """Name research as research: what shares its name with a unit or building is its upgrade, and never many."""
        found: list[str] = []
        for name in names:
            if name.startswith("@"):
                found += self.catalogue.groups[name[1:]].names
            else:
                found.append(f"{name} upgrade" if name in self.catalogue.things else name)
        return join(found)

    def stat(self, effect: Effect) -> str:
        if effect.stat in ("armor", "attack"):
            word = "armour" if effect.stat == "armor" else "attack"
            if effect.damage_class in ("melee", "pierce"):
                return f"{effect.damage_class} {word}"
            return f"{word} against {effect.damage_class}"
        return STATS[effect.stat]

    def card(self, piece: Piece, version: str) -> str:
        """Give the text of one version of a piece, and to whom it is of use."""
        return f"{self.text(piece, version)}{self._of_use(piece, version)}"

    def text(self, piece: Piece, version: str) -> str:
        """Give what one version of a piece does."""
        everyone = piece.slot == "team" or all(each.team for each in piece.versions[version])
        parts = [
            replace(part, team=effects[0].team and not everyone)
            for effects in _series(piece.versions[version])
            for part in self._parts(effects)
        ]
        # One's own parts first, so that each mark stands with what it belongs to.
        text = "; ".join(each.text() for each in merged(sorted(parts, key=lambda each: each.team)))
        if everyone:
            text = f"{text}{TEAM}"
        text = f"{piece.technology} ({piece.age.capitalize()} Age). {text}" if piece.technology else text
        return text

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
            return f". Only of use to {join(sorted(found))}."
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

    def _parts(self, effects: list[Effect]) -> list[Part]:
        """Give the parts of one series of effects, one for each age."""
        first = effects[0]
        who = self.names(first.on)
        if first.but:
            who += f" except {self.names(first.but)}"
        ages = _ages(effects)
        if first.do == "as_game":
            said = self.catalogue.borrowed[first.stat].says
            return [Part(change, what, whom, ages=ages) for change, what, whom in said]
        if first.do in _IN_STEPS:
            return [replace(_IN_STEPS[first.do](effects, who), ages=ages)]
        if len(effects) > 1 and first.do not in _NUMBERS and first.stat not in _BY_AGE:
            raise BadDataError(f"{first.do} has a value for each age, and no sentence for that.")
        if said := _other_than_usual(effects, who) or in_words(effects, who, self._kinds.of(first)):
            return [replace(each, ages=ages) for each in said]
        if first.do == "give":
            return [replace(_given(first), ages=ages)]
        if first.do in _NUMBERS:
            return [Part(_NUMBERS[first.do](effects), self.stat(first), who, ages=ages)]
        return [replace(SPECIAL[first.do](self, first, who), ages=ages)]


def _given(effect: Effect) -> Part:
    """Say what a player gets once."""
    change = signed([value_of(effect)])
    if effect.stat == "population_cap":  # nobody starts with a limit, it is raised
        return Part(change, "population limit")
    return Part(change, f"starting {STATS[effect.stat]}")


def _ages(effects: list[Effect]) -> str:
    if not any(each.from_age for each in effects):
        return ""
    ages = [each.from_age or AGES[0] for each in effects]
    return f"from the {'/'.join(age.capitalize() for age in ages)} Age"


def _percents(effects: list[Effect]) -> str:
    return percent(totals(effects, 1.0, lambda total, value: total * value))


def _add(effects: list[Effect]) -> str:
    return signed(totals(effects, 0.0, lambda total, value: total + value))


# The verbs that can have a value for each age.
_IN_STEPS: dict[str, Callable[[list[Effect], str], Part]] = {
    "bonus_damage": lambda effects, who: Part(_percents(effects), "bonus damage", who),
    "forbid": lambda _effects, who: Part("no", who),
    "no_woods": lambda _effects, _who: Part("no", "trees on the map"),
    "techs_cost_all": lambda effects, _who: Part(
        signed([round(((each.sets or 1) - 1) * 100) for each in effects], "%"), "cost", "all technologies"
    ),
}

_NUMBERS: dict[str, Callable[[list[Effect]], str]] = {
    "times": _percents,
    "player_times": _percents,
    "add": _add,
}
_BY_AGE = ("work_rate", "reload_time")  # Said in words, and they can grow with the ages.


def _series(effects: tuple[Effect, ...]) -> list[list[Effect]]:
    """Put the effects together that differ only in their age and value."""
    found: dict[Effect, list[Effect]] = {}
    for each in effects:
        found.setdefault(replace(each, value=None, sets=None, from_age=""), []).append(each)
    return [sorted(each, key=lambda e: AGES.index(e.from_age) if e.from_age else 0) for each in found.values()]


def _other_than_usual(effects: list[Effect], who: str) -> list[Part] | None:
    """Give the words for a number that would read badly as a change of its stat."""
    effect = effects[0]
    if effect.do == "times" and effect.value == 0 and effect.stat.endswith("_cost"):
        return [Part("no", STATS[effect.stat], who)]
    if effect.stat == "bonus_damage_resistance":
        return [Part(f"-{round(value_of(effect) * 100)}%", "bonus damage taken", who)]
    if effect.stat == "armor" and effect.do == "add" and effect.damage_class not in ("melee", "pierce"):
        # Armour against a class of attack only takes from the extra damage that such attacks do.
        less = signed([-each for each in totals(effects, 0.0, lambda total, value: total + value)])
        source = _AGAINST.get(effect.damage_class, effect.damage_class)
        return [Part(less, f"bonus damage taken from anti-{source} attacks", who)]
    return None


_AGAINST = {"standard buildings": "building", "stone defenses": "stone-defence"}


# Verbs that give the thing themselves, so that everybody can use them.
BRINGS = (
    "train",
    "buildings_available",
    "units_available",
    "train_at",
    "comes_free",
    "start_units",
    "genitour_at_range",
    "villagers_to_units",
)
_MOST = 28  # Half of the civilizations.
_NAMED = 5  # Up to here the civilizations are named.
