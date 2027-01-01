"""No price goes lower than all discounts together may take it: 80% off for you and 90% for a computer.

Everything counts: what the game gives a civilization by itself, what is added to a price or taken from it, and every
factor on it. What the game gives is not in the script, so it is worked out here and only the script is cut to what
is left. It is taken as it stands in the Imperial Age, so no age goes past the end. What a single thing makes free
stays free, and so do the buildings that `data/caps.json` names.
"""

from collections.abc import Iterator, Sequence
from dataclasses import replace
from typing import final

from crucible.civs.load import CLASS, Catalogue
from crucible.civs.model import Effect, Piece
from crucible.civs.official import ATTRIBUTES
from crucible.give.caps import VILLAGERS, buildings, load
from crucible.give.commands import UndeliverableError, technologies_of
from crucible.give.model import Change, Command

_RESOURCES = ("food", "wood", "gold", "stone")
_ATTRIBUTES = {str(ATTRIBUTES[f"{each}_cost"]): each for each in _RESOURCES}
_TECHNOLOGY = {f"cAttr{how}{each.title()}Cost": each for each in _RESOURCES for how in ("Mul", "Add")}
_VILLAGER_CLASS = 904  # its number of the class of all Villagers
_THINGS, _TECHNOLOGIES = "things", "technologies"

type Key = tuple[str, str, int]  # `_THINGS` or `_TECHNOLOGIES`, a resource, a number


def _share(*, player: bool) -> float:
    """Give the part of a price that is always left."""
    caps = load()
    return 1 - (caps.discount_player if player else caps.discount_computer) / 100


def _keys_of(command: Change) -> tuple[Key, ...]:
    """Name the prices that a command of the script changes."""
    if command.effect in ("cMulAttribute", "cAddAttribute") and (resource := _ATTRIBUTES.get(command.what)):
        numbers = VILLAGERS if command.target == _VILLAGER_CLASS else (command.target,)
        return tuple((_THINGS, resource, n) for n in numbers)
    if command.effect == "cModifyTech" and (resource := _TECHNOLOGY.get(command.what)):
        return ((_TECHNOLOGIES, resource, command.target),)
    return ()


def _is_factor(command: Change) -> bool:
    return command.effect == "cMulAttribute" or command.what.startswith("cAttrMul")


def _lowers(command: Change) -> bool:
    return command.value < 1 if _is_factor(command) else command.value < 0


def _buildings(catalogue: Catalogue, *, every: str, names: tuple[str, ...]) -> set[int]:
    """Write out what a list by a rule, such as all buildings, names among the things."""
    kind = {n for found in catalogue.things.values() for n in found if (n in buildings()) == (every == "building")}
    return kind | {n for name in names for n in catalogue.things.get(name, ())}


def _things(catalogue: Catalogue, targets: tuple[str, ...]) -> set[int]:
    found: set[int] = set()
    for target in targets:
        if target.startswith(CLASS):
            continue
        group = catalogue.groups[target[1:]] if target.startswith("@") else None
        if group and group.every:
            found |= _buildings(catalogue, every=group.every, names=group.things)
        else:
            for name in group.things if group else (target,):
                found.update(catalogue.things.get(name, ()))
    return found


def _priced(catalogue: Catalogue, effect: Effect) -> Iterator[tuple[Key, float, float]]:
    """Give each price that an effect of a civilization changes, with its factor and what is added."""
    if effect.do in ("times", "add") and effect.stat.endswith("_cost"):
        kind, resources = _THINGS, (effect.stat.removesuffix("_cost"),)
        numbers = _things(catalogue, effect.on) - _things(catalogue, effect.but)
    elif effect.do in ("techs_cost", "techs_add"):
        kind, resources = _TECHNOLOGIES, effect.resources or _RESOURCES
        try:
            numbers = set(technologies_of(catalogue, effect))
        except (KeyError, UndeliverableError):
            return
    elif effect.do == "techs_cost_all":
        kind, resources = _TECHNOLOGIES, _RESOURCES
        numbers = {n for found in catalogue.bases.get(_TECHNOLOGIES, {}).values() for n in found}
    else:
        return
    factor, amount = effect.value, 0.0
    if effect.do == "techs_cost_all":
        factor = effect.sets
    elif effect.do in ("add", "techs_add"):
        factor, amount = 1.0, effect.value or 0.0
    for resource in resources:
        for number in numbers:
            yield (kind, resource, number), 1.0 if factor is None else factor, amount


@final
class Prices:
    """What a player pays, as far as it has been followed. A price that nothing is known about has no end."""

    def __init__(self, catalogue: Catalogue) -> None:
        self._bases = catalogue.bases
        self._held: dict[Key, float] = {}
        self._added: dict[Key, float] = {}  # what was moved onto a resource that a thing did not cost before

    def base(self, key: Key) -> float:
        kind, resource, number = key
        return self._bases.get(kind, {}).get(resource, {}).get(number, 0)

    def now(self, key: Key) -> float:
        return self._held.get(key, self.base(key))

    def change(self, key: Key, factor: float, amount: float) -> None:
        if amount > 0 and not self.base(key):
            self._added[key] = self._added.get(key, 0.0) + amount
        self._held[key] = self.now(key) * factor + amount

    def least(self, key: Key, share: float) -> float:
        return (self.base(key) or self._added.get(key, 0.0)) * share


def _own(catalogue: Catalogue, civ: str, team: Sequence[str], forbidden: set[int]) -> Iterator[Piece]:
    """Give the pieces that the game itself gives a player: those of his civilization, and its allies' team bonuses."""
    for piece in catalogue.pieces.values():
        if piece.civ not in (team if piece.slot == "team" else (civ,)):
            continue
        if piece.slot != "technology" or not forbidden & set(catalogue.technologies.get(piece.technology, ())):
            yield piece


def _by_itself(catalogue: Catalogue, commands: Sequence[Command], civ: str, team: Sequence[str]) -> Prices:
    """Give the prices of a player before the script."""
    forbidden = {c.target for c in commands if isinstance(c, Change) and c.effect == "cDisableTech"}
    prices = Prices(catalogue)
    for piece in _own(catalogue, civ, team, forbidden):
        for effect in piece.versions.get("normal", ()):
            for key, factor, amount in _priced(catalogue, effect):
                if prices.base(key):
                    prices.change(key, factor, amount)
    return prices


def _followed(
    catalogue: Catalogue, commands: Sequence[Command], civ: str, team: Sequence[str], *, player: bool
) -> tuple[list[Command], Prices]:
    """Give the commands cut to the end, and what the player pays after them."""
    prices = _by_itself(catalogue, commands, civ, team)
    share = _share(player=player)
    free = {n for name in load().free for n in catalogue.things.get(name, ())}
    found = list(commands)
    changes = [(at, c) for at, c in enumerate(found) if isinstance(c, Change) and _keys_of(c)]
    # What makes a price higher comes first, as it takes a piece away that the game gave. Then in the script's order.
    for at, command in sorted(changes, key=lambda each: (_lowers(each[1]), each[1].age, each[1].of)):
        value = command.value
        factor = _is_factor(command)
        cut = _lowers(command) and not command.uncapped and not (factor and not value)
        for key in _keys_of(command):
            if not cut or (key[0] == _THINGS and key[2] in free):
                continue
            now, least = prices.now(key), prices.least(key, share)
            if least <= 0:
                continue
            if factor:
                value = max(value, min(1.0, least / now)) if now > 0 else 1.0
            else:
                value = max(value, min(0.0, least - now))
        for key in _keys_of(command):
            prices.change(key, *((value, 0.0) if factor else (1.0, value)))
        found[at] = replace(command, value=value)
    return found, prices


def floored(
    catalogue: Catalogue, commands: Sequence[Command], civ: str, team: Sequence[str], *, player: bool
) -> list[Command]:
    """Give the commands with no price past what all discounts may take from it.

    `civ` is the player's civilization and `team` those of his team, his own among them.
    """
    return _followed(catalogue, commands, civ, team, player=player)[0]


def further(
    catalogue: Catalogue, part: float, commands: Sequence[Command], whose: tuple[str, Sequence[str]], *, player: bool
) -> float:
    """Give the factor that a further cut of the Villagers' food price to `part` of it may take."""
    prices = _followed(catalogue, commands, *whose, player=player)[1]
    share = _share(player=player)
    found = part
    for number in VILLAGERS:
        key = (_THINGS, "food", number)
        if (now := prices.now(key)) > 0 and (least := prices.least(key, share)) > 0:
            found = max(found, min(1.0, least / now))
    return found
