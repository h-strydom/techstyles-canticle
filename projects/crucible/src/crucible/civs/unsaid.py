"""Finds what the data does for a civilization, or with one of its unique technologies, that no effect of ours says.

The other comparison starts from our effects, so it cannot see what we forgot. This one starts from the commands of
the data: it works out what they change in the end, and takes away all that some Normal effect speaks of.
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Piece
from techtree.prices import ALLIED
from techtree.tree import Command, Tree

UNSAID = "in the game only"

_SET, _RESOURCE, _ADD, _TIMES, _TIMES_RESOURCE, _TECH_COST, _TECH_TIME = 0, 1, 4, 5, 6, 101, 103
_ARMOUR, _ATTACK = 8, 9
# Attributes that a player can see. The others are pictures, sounds and how a projectile is drawn.
_SEEN = {
    0: "hit_points",
    1: "line_of_sight",
    2: "garrison",
    5: "speed",
    8: "armor",
    9: "attack",
    10: "reload_time",
    12: "range",
    13: "work_rate",
    14: "carry_capacity",
    20: "shortest_range",
    21: "room",
    22: "blast_width",
    24: "bonus_damage_resistance",
    100: "cost",
    101: "train_time",
    102: "projectiles",
    103: "food_cost",
    104: "wood_cost",
    105: "gold_cost",
    106: "stone_cost",
    107: "max_projectiles",
    109: "regeneration",
    110: "population",
}  # fmt
# Resources of a player that stand for something he can see.
_RESOURCES = (0, 1, 2, 3, 32, 36, 47, 85, 91, 92, 93, 94, 191, 216, 218, 236, 241, 266, 267, 271, 273, 287, 297, 502)
# What a verb that is not a plain number speaks of.
_VERB_ATTRIBUTES: dict[str, tuple[int, ...]] = {
    "housing": (21,),
    "ignore_armour": (),
    "trample": (22,),
    "warwolf": (22,),
    "no_min_range": (20,),
    "castle_heal": (),
    "heal_range": (12, 1),
    "accuracy": (),
    "pass_through": (),
    "tech_effects": (0, 5, 13),
    "tech_effect_mul": (_ARMOUR, _ATTACK),
    "techs_apply_to": (0, 1, 5, 8, 9, 12, 13),
    "lasts_longer": (101,),
    "damage_taken": (_ARMOUR,),
    "no_houses": (0, 1),
    "gather_mul": (13,),
    "building_attack_mul": (_ATTACK,),
    "attack_mul": (_ATTACK,),
    "bonus_damage": (_ATTACK,),
    "pack_speed": (10, 13),
    "gold_to_food": (100, 103, 105),
}  # fmt
_VERB_RESOURCES: dict[str, tuple[int, ...]] = {
    "start_units": (),
    "comes_free": (33,),  # The game creates them by one of its effect functions.
    "conversion_resist": (178, 179),
    "techs_cost_all": (85,),
    "extra_town_centers": (218,),
    "repair_cost": (271,),
    "high_ground_resist": (273,),
    "gather_gold": (236,),
    "enemy_relic_rate": (191,),
    "lasts_longer": (47, 216),
    "also_gathers": (241, 266, 267, 287, 297, 502),
    "gather_mul": (191,),
}  # fmt
_STARTING = {"food": (0, 91), "wood": (1, 92), "stone": (2, 93), "gold": (3, 94), "farm_food": (36,)}
_PLAYER = {"relic_gold_rate": (191,), "population_cap": (32,)}
_CLASSES = range(900, 964)  # XS names a class of units by 900 more than the data's number.
_NEAR = 0.2  # On a probe of 100. The data rounds: 1.15 times 0.87 is meant as 1.
# Verbs that reach everything where they name nothing.
_EVERYTHING = ("tech_effects", "tech_effect_mul", "techs_apply_to", "lasts_longer", "gather_mul")


@dataclass(frozen=True)
class Spoken:
    """What a list of effects speaks of."""

    things: frozenset[tuple[int, int]]  # The number of a thing and an attribute.
    resources: frozenset[int]
    technologies: frozenset[int]


def _ids(catalogue: Catalogue, tree: Tree, targets: Iterable[str]) -> set[int]:
    found: set[int] = set()
    for target in targets:
        if target.startswith("@"):
            group = catalogue.groups[target[1:]]
            found |= _ids(catalogue, tree, group.things)
            if group.every:
                found |= {n for n, t in tree.things.items() if (t.group == "buildings") == (group.every == "building")}
        else:
            found |= set(catalogue.things.get(target, ()))
    return found


def _technology_ids(catalogue: Catalogue, targets: Iterable[str]) -> set[int]:
    found: set[int] = set()
    for target in targets:
        if target.startswith("@"):
            found |= _technology_ids(catalogue, catalogue.groups[target[1:]].technologies)
        else:
            found |= set(catalogue.technologies.get(target, ()))
    return found


def _attributes(effect: Effect) -> tuple[int, ...]:
    if effect.do == "build_bonus":
        return tuple({"food": 27, "stone": 26}.get(each, -1) for each in effect.resources)
    if effect.do in _VERB_ATTRIBUTES:
        return _VERB_ATTRIBUTES[effect.do]
    numbers = tuple(n for n, name in _SEEN.items() if name == effect.stat)
    if effect.stat == "range":
        return (*numbers, 1)  # The data lets him see as far as he shoots.
    return (*numbers, 100) if effect.stat.endswith("_cost") else numbers


def _meant(tree: Tree, target: int) -> set[int]:
    """Give the things that the target of a script's command stands for: one, or all of a class."""
    if target not in _CLASSES:
        return {target}
    return {n for n, thing in tree.things.items() if thing.kind == target - _CLASSES.start}


def spoken(catalogue: Catalogue, tree: Tree, effects: Iterable[Effect]) -> Spoken:
    """Gather all that the effects speak of."""
    things: set[tuple[int, int]] = set()
    resources: set[int] = set()
    technologies: set[int] = set()
    for effect in effects:
        if effect.do == "as_game":
            for _age, how, target, what, _value in catalogue.borrowed[effect.stat].commands:
                if how.endswith("Attribute"):
                    things |= {(n, int(what)) for n in _meant(tree, target)}
                elif how.endswith("Resource"):
                    resources.add(target)
            continue
        numbers = _ids(catalogue, tree, effect.on) - _ids(catalogue, tree, effect.but)
        if effect.do in _EVERYTHING and not effect.on:
            numbers = set(tree.things)
        if effect.do == "no_houses":
            numbers = {n for n, thing in tree.things.items() if thing.name == "House"}
        # What lasts longer is gathered more slowly, and only an effect that says so covers the work rate.
        slowed = (13,) if effect.do == "lasts_longer" and effect.times else ()
        things |= {(n, attribute) for n in numbers for attribute in (*_attributes(effect), *slowed)}
        resources |= set(_VERB_RESOURCES.get(effect.do, ()))
        if effect.do in ("give", "player_times"):
            resources |= set(_STARTING.get(effect.stat, _PLAYER.get(effect.stat, ())))
        if effect.do.startswith("age_up"):
            resources |= {0, 1, 2, 3}
        held_back = _technology_ids(catalogue, effect.but_technologies)
        technologies |= _technology_ids(catalogue, effect.technologies) - held_back
    return Spoken(frozenset(things), frozenset(resources), frozenset(technologies))


def _after(commands: list[Command], start: float) -> float:
    value = start
    for command in commands:
        kind = command.kind % ALLIED
        value = {_SET: command.d, _TIMES: value * command.d}.get(kind, value + command.d)
    return value


def _change(commands: list[Command]) -> str:
    """Say what the commands on one attribute do in the end, or nothing where they cancel out."""
    low, high = _after(commands, 100.0), _after(commands, 200.0)
    if abs(low - 100) < _NEAR and abs(high - 200) < _NEAR:
        return ""
    if abs(low - high) < _NEAR:
        return f"={low:g}"
    if abs(high - 2 * low) < _NEAR:
        return f"x{round(low / 100, 3):g}"
    return f"+{round(low - 100, 3):g}"


def _reached(tree: Tree, command: Command, playable: frozenset[int]) -> list[int]:
    if command.a >= 0:
        return [command.a] if command.a in playable else []
    return [n for n, t in tree.things.items() if t.kind == command.b and n in playable and t.places]


def _things(tree: Tree, commands: list[Command], said: Spoken, playable: frozenset[int]) -> Iterator[str]:
    changes: dict[tuple[int, int, int], list[Command]] = {}
    for command in commands:
        if command.kind % ALLIED not in (_SET, _ADD, _TIMES) or command.kind >= _TECH_COST or command.c not in _SEEN:
            continue
        kind, amount = divmod(round(abs(command.d)), 256) if command.c in (_ARMOUR, _ATTACK) else (0, 0)
        if command.c in (_ARMOUR, _ATTACK):
            command = command._replace(d=amount if command.d >= 0 else -amount)  # noqa: PLW2901 the command is read unpacked from here on
            command = command._replace(d=command.d / 100) if command.kind % ALLIED == _TIMES else command  # noqa: PLW2901 a packed multiply is a percentage
        for number in _reached(tree, command, playable):
            changes.setdefault((number, command.c, kind), []).append(command)
    found: dict[str, set[str]] = {}
    for (number, attribute, _class), own in changes.items():
        change = _change(own)
        if change and (number, attribute) not in said.things and tree.things[number].name:
            found.setdefault(f"{_SEEN[attribute]} {change}", set()).add(tree.things[number].name)
    for change, names in sorted(found.items()):
        yield f"{change}: {', '.join(sorted(names))}"


def _players(commands: list[Command], said: Spoken) -> Iterator[str]:
    changes = {c.a: c for c in commands if c.kind % ALLIED in (_RESOURCE, _TIMES_RESOURCE) and c.kind < _TECH_COST}
    for number in sorted(set(changes) & set(_RESOURCES) - said.resources):
        yield f"resource {number} changes"


def _researches(tree: Tree, commands: list[Command], said: Spoken) -> Iterator[str]:
    names = {
        tree.technologies[c.a].name
        for c in commands
        if c.kind in (_TECH_COST, _TECH_TIME) and c.a in tree.technologies and c.a not in said.technologies
    }
    if names - {""}:
        yield f"cost of technology: {', '.join(sorted(names - {''}))}"


def left(tree: Tree, commands: list[Command], said: Spoken, playable: frozenset[int]) -> list[str]:
    """List what these commands do that nothing speaks of."""
    return [*_things(tree, commands, said, playable), *_players(commands, said), *_researches(tree, commands, said)]


def normal(pieces: Iterable[Piece]) -> list[Effect]:
    """Give the effects of the Normal versions."""
    return [effect for piece in pieces for effect in piece.versions["normal"]]
