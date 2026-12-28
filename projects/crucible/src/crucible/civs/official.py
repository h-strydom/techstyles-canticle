"""Compares the Normal version of each piece with the official civilization, as the game's own data has it.

It reads the commands that the technology tree keeps. Ages are not compared, only values and targets. A verb that the
game does in another way than by a plain command is listed as not compared.
"""

from collections.abc import Iterator
from dataclasses import dataclass

from crucible.civs.load import CLASS, Catalogue
from crucible.civs.model import Effect, Piece
from techtree.prices import ALLIED, Prices
from techtree.rules import Game
from techtree.tree import BUILDING, Command, People, Tree
from techtree.walk import Player

SAME, VALUE, MISSING, WIDER, UNREAD = (
    "same",
    "other value",
    "not in the game's data",
    "also in the game",
    "not compared",
)
_SET, _RESOURCE, _ADD, _TIMES, _TIMES_RESOURCE = 0, 1, 4, 5, 6
ATTRIBUTES = {
    "hit_points": 0,
    "line_of_sight": 1,
    "speed": 5,
    "armor": 8,
    "attack": 9,
    "reload_time": 10,
    "range": 12,
    "work_rate": 13,
    "carry_capacity": 14,
    "first_storage": 21,
    "blast_width": 22,
    "bonus_damage_resistance": 24,
    "train_time": 101,
    "projectiles": 102,
    "food_cost": 103,
    "wood_cost": 104,
    "gold_cost": 105,
    "stone_cost": 106,
    "max_projectiles": 107,
    "regeneration": 109,
    "population": 110,
}
# What a player starts with has resources of its own.
STARTING = {"food": 91, "wood": 92, "gold": 94}
PLAYER_RESOURCES = {"food": 0, "wood": 1, "gold": 3, "population_cap": 32, "farm_food": 36, "relic_gold_rate": 191}
DAMAGE_CLASSES = {
    "pierce": 3,
    "melee": 4,
    "all buildings": 11,
    "stone defenses": 13,
    "archers": 15,
    "standard buildings": 21,
    "skirmishers": 38,
}
_COSTS = ("food_cost", "wood_cost", "gold_cost", "stone_cost")
_NEAR = 0.006
_ROUNDED = 0.03  # Prices and times are whole numbers in the game.
_VILLAGERS = 4  # The game's class.
RESOURCE_NUMBERS = {"food": 0, "wood": 1, "stone": 2, "gold": 3}


@dataclass(frozen=True)
class Difference:
    """What we found for one effect of one piece."""

    piece: str
    what: str  # SAME, VALUE, MISSING, WIDER or UNREAD.
    text: str


class Official:
    """The bonuses of one civilization in the data."""

    def __init__(self, tree: Tree, catalogue: Catalogue, civ: str) -> None:
        self.tree: Tree = tree
        self.catalogue: Catalogue = catalogue
        self.people: People = tree.people(civ)
        self.own: dict[int, tuple[Command, ...]] = {
            number: each.does for number, each in tree.technologies.items() if each.people == self.people.number
        }
        self.unique: dict[str, int] = {tree.technologies[n].name: n for n in self.own if tree.technologies[n].places}
        reach = Player(tree, Game(civ)).reach()
        self.reach: frozenset[int] = reach.things
        self.researched: frozenset[int] = reach.technologies

    def commands(self, piece: Piece) -> list[Command]:
        """Give the commands where this piece would stand in the data."""
        if piece.slot == "team":
            return list(self.people.team)
        if piece.slot == "technology":
            number = self.unique.get(piece.technology)
            return list(self.own.get(number, ())) if number is not None else []
        unique = set(self.unique.values())
        return [*self.people.tree, *(c for n, does in self.own.items() if n not in unique for c in does)]

    def numbers(self, targets: tuple[str, ...]) -> dict[str, tuple[int, ...]]:
        """Give each named thing that the targets stand for, with its numbers. Classes are numbers below zero."""
        found: dict[str, tuple[int, ...]] = {}
        for target in targets:
            if target.startswith("@"):
                group = self.catalogue.groups[target[1:]]
                found.update({name: self.catalogue.things[name] for name in group.things})
                if group.every:
                    found.update(self._every(group.every))
            elif not target.startswith(CLASS):
                found[target] = self.catalogue.things[target]
        return found

    def _every(self, what: str) -> dict[str, tuple[int, ...]]:
        """Give all buildings, or all that is not one, as far as somebody can make it."""
        found: dict[str, list[int]] = {}
        for number, thing in self.tree.things.items():
            if thing.name and thing.places and (thing.group == BUILDING) == (what == "building"):
                found.setdefault(thing.name, []).append(number)
        return {name: tuple(numbers) for name, numbers in found.items()}

    def has(self, numbers: tuple[int, ...]) -> bool:
        """Say whether the civilization can come to have one of these.

        Nobody trains a villager at a job, so the walk never finds one. Everybody has them.
        """
        things = self.tree.things
        return bool(set(numbers) & self.reach) or any(n in things and things[n].kind == _VILLAGERS for n in numbers)


def _same(one: float, other: float) -> bool:
    return abs(one - other) < _NEAR


def _expected(effect: Effect) -> tuple[int, tuple[int, ...], float]:
    """Give the command that would do this: its kind, the attributes that count and the value."""
    value = effect.value or 0.0
    kind = {"times": _TIMES, "faster": _TIMES, "add": _ADD}[effect.do]
    attributes = [ATTRIBUTES[effect.stat]]
    if effect.do == "faster":
        value = 1 / value
    if effect.stat in ("armor", "attack"):
        packed = DAMAGE_CLASSES[effect.damage_class] * 256 + abs(value)
        value = packed if value >= 0 else -packed
    return kind, tuple(attributes), value


def _targets(official: Official, effect: Effect) -> dict[str, tuple[int, ...]]:
    """Give what the effect names and the civilization can have. Only that can differ."""
    skipped = official.numbers(effect.but)
    return {
        name: numbers
        for name, numbers in official.numbers(effect.on).items()
        if name not in skipped and official.has(numbers)
    }


def _shown(effect: Effect, value: float) -> str:
    """Unpack an attack or armor value into its class and amount."""
    if effect.stat not in ("armor", "attack"):
        return f"{round(value, 4):g}"
    kind, amount = divmod(round(abs(value)), 256)
    return f"{'-' if value < 0 else ''}{amount} against class {kind}"


def _attribute(official: Official, piece: Piece, effect: Effect) -> Iterator[Difference]:
    kind, attributes, value = _expected(effect)
    commands = [c for c in official.commands(piece) if c.kind in (kind, kind + ALLIED) and c.c in attributes]
    targets = _targets(official, effect)
    said = f"{effect.do} {effect.stat} {effect.value:g}"
    if not targets:
        yield Difference(piece.key, UNREAD, f"{said}: nothing of it that the civilization can have")
        return
    hits: dict[str, list[float]] = {}
    for name, numbers in targets.items():
        kinds = {official.tree.things[n].kind for n in numbers if n in official.tree.things}
        hits[name] = [c.d for c in commands if c.a in numbers or (c.a < 0 and c.b in kinds)]
    found = [name for name, values in hits.items() if any(_same(v, value) for v in values)]
    other = {name: values for name, values in hits.items() if values and name not in found}
    missing = [name for name, values in hits.items() if not values]
    if found and not other and not missing:
        yield Difference(piece.key, SAME, said)
    if other:
        seen = sorted({_shown(effect, v) for values in other.values() for v in values})
        yield Difference(piece.key, VALUE, f"{said}: the data has {', '.join(seen)} for {', '.join(sorted(other))}")
    if missing:
        yield Difference(piece.key, MISSING, f"{said}: nothing for {', '.join(sorted(missing))}")
    wider = _wider(official, [c for c in commands if _same(c.d, value)], official.numbers(effect.on))
    if wider and found:
        yield Difference(piece.key, WIDER, f"{said}: the data also gives it to {', '.join(wider)}")


def _wider(official: Official, commands: list[Command], targets: dict[str, tuple[int, ...]]) -> list[str]:
    ours = {n for numbers in targets.values() for n in numbers}
    things = official.tree.things
    found = {
        things[c.a].name
        for c in commands
        if c.a in things and c.a not in ours and c.a in official.reach and things[c.a].name
    }
    return sorted(found - set(targets))


def _price(official: Official, piece: Piece, effects: list[Effect]) -> Iterator[Difference]:
    """Compare what things cost after all of the data's bonus with what the piece makes of the price, age by age."""
    first = effects[0]
    resource = RESOURCE_NUMBERS[first.stat.removesuffix("_cost")]
    after = Prices(official.tree)
    after.apply(official.commands(piece))
    expected, added = 1.0, 0.0
    for each in effects:
        expected *= (each.value or 0.0) if each.do == "times" else 1.0
        added += (each.value or 0.0) if each.do == "add" else 0.0
    said = f"{first.do} {first.stat} {expected if first.do == 'times' else added:.3g}"
    other: dict[str, str] = {}
    checked = 0
    for name, numbers in _targets(official, first).items():
        for number in numbers:
            old = official.tree.things.get(number)
            if not old or not old.cost.get(resource) or number not in official.reach:
                continue
            checked += 1
            new = after.things[number].get(resource, 0.0)
            wanted = old.cost[resource] * expected + added
            if abs(new - max(wanted, 0.0)) > max(1.0, 0.02 * old.cost[resource]):
                other[name] = f"{name} {new:.0f} instead of {wanted:.0f}"
    if other:
        yield Difference(piece.key, VALUE, f"{said}: the data makes {', '.join(sorted(other.values()))}")
    elif checked:
        yield Difference(piece.key, SAME, said)
    else:
        yield Difference(piece.key, UNREAD, f"{said}: no price to compare")


def _player(official: Official, piece: Piece, effect: Effect) -> Iterator[Difference]:
    kind = _RESOURCE if effect.do == "give" else _TIMES_RESOURCE
    resources = {PLAYER_RESOURCES[effect.stat]}
    if effect.do == "give" and effect.stat in STARTING:
        resources.add(STARTING[effect.stat])
    values = [c.d for c in official.commands(piece) if c.kind in (kind, kind + ALLIED) and c.a in resources]
    said = f"{effect.do} {effect.stat} {effect.value:g}"
    if not values:
        yield Difference(piece.key, MISSING, said)
    elif any(_same(v, effect.value or 0) for v in values):
        yield Difference(piece.key, SAME, said)
    else:
        yield Difference(piece.key, VALUE, f"{said}: the data has {sorted(set(values))}")


def _technologies(official: Official, targets: tuple[str, ...]) -> dict[str, int]:
    names: list[str] = []
    for target in targets:
        names += official.catalogue.groups[target[1:]].technologies if target.startswith("@") else [target]
    return {name: official.catalogue.technologies[name][0] for name in names}


def _ratios(official: Official, piece: Piece, effect: Effect, number: int) -> list[float]:
    """Give what the data's bonus makes of the cost or the time of one technology, as a share of before."""
    technology = official.tree.technologies[number]
    before, after = Prices(official.tree), Prices(official.tree)
    after.apply(official.commands(piece))
    old_cost, old_time = before.of_technology(number, technology)
    new_cost, new_time = after.of_technology(number, technology)
    if effect.do == "techs_time":
        return [new_time / old_time] if old_time else []
    wanted = [RESOURCE_NUMBERS[each] for each in effect.resources] or list(old_cost)
    return [new_cost.get(r, 0) / old_cost[r] for r in wanted if old_cost.get(r)]


def _research(official: Official, piece: Piece, effect: Effect) -> Iterator[Difference]:
    targets = _technologies(official, effect.technologies)
    skipped = _technologies(official, effect.but_technologies)
    other: list[str] = []
    checked = 0
    for name, number in targets.items():
        if name in skipped or number not in official.researched:
            continue
        ratios = _ratios(official, piece, effect, number)
        checked += bool(ratios)
        if any(abs(r - (effect.value or 0)) > _ROUNDED for r in ratios):
            other.append(f"{name} ({'/'.join(f'{r:.2f}' for r in ratios)})")
    said = f"{effect.do} {effect.value:g}"
    if other:
        yield Difference(piece.key, VALUE, f"{said}: the data makes {', '.join(sorted(other))}")
    elif checked:
        yield Difference(piece.key, SAME, f"{said} on {checked} technologies")
    else:
        yield Difference(piece.key, UNREAD, f"{said}: no price or time to compare")


def _train(official: Official, piece: Piece, effect: Effect) -> Iterator[Difference]:
    missing = [name for name, numbers in official.numbers(effect.on).items() if not set(numbers) & official.reach]
    if missing:
        yield Difference(piece.key, MISSING, f"the civilization cannot reach {', '.join(missing)}")
    else:
        yield Difference(piece.key, SAME, f"reaches {', '.join(effect.on)}")


def _effect(official: Official, piece: Piece, effect: Effect) -> Iterator[Difference]:
    if effect.do in ("times", "add", "faster"):
        yield from _attribute(official, piece, effect)
    elif effect.do in ("give", "player_times"):
        yield from _player(official, piece, effect)
    elif effect.do in ("techs_cost", "techs_time"):
        yield from _research(official, piece, effect)
    elif effect.do == "train":
        yield from _train(official, piece, effect)
    else:
        yield Difference(piece.key, UNREAD, effect.do)


def _piece(official: Official, piece: Piece) -> Iterator[Difference]:
    prices: dict[tuple[str, str, tuple[str, ...], tuple[str, ...]], list[Effect]] = {}
    for effect in piece.versions["normal"]:
        if effect.stat in _COSTS and effect.do in ("times", "add"):
            prices.setdefault((effect.do, effect.stat, effect.on, effect.but), []).append(effect)
        else:
            yield from _effect(official, piece, effect)
    for effects in prices.values():
        yield from _price(official, piece, effects)


def compare(tree: Tree, catalogue: Catalogue) -> list[Difference]:
    """Compare every Normal version with its civilization in this tree."""
    found: list[Difference] = []
    civs: dict[str, Official] = {}
    for piece in catalogue.pieces.values():
        official = civs.setdefault(piece.civ, Official(tree, catalogue, piece.civ))
        if piece.slot == "technology" and piece.technology not in official.unique:
            found.append(Difference(piece.key, MISSING, f"no unique technology {piece.technology}"))
            continue
        found += _piece(official, piece)
    return list(dict.fromkeys(found))


def names_not_in(tree: Tree, catalogue: Catalogue) -> list[str]:
    """List the names of our tables that this tree does not know under their numbers."""
    wrong: list[str] = []
    for name, numbers in catalogue.technologies.items():
        wrong += [name for n in numbers if n not in tree.technologies]
    for name, numbers in catalogue.things.items():
        known = [n for n in numbers if n in tree.things]
        wrong += [name] if not known else []
    return wrong
