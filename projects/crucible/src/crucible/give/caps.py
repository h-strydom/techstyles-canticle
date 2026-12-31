"""The most that each kind of effect gives one player, over everything that gives it, from `data/caps.json`.

A battle's script is cut to these: modifiers, pieces of civilizations and bought upgrades count together. What the
game itself gives a civilization is not in the script, so it is not counted. A discount counts as one where it is a
factor on a price; a price that is lowered by a fixed amount is left as it is.
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import cast

from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES, PLAYER_RESOURCES
from crucible.give.model import Change, Command, Gift

FILE = Path(__file__).parent / "data" / "caps.json"
VILLAGERS = (83, 293)  # the game's numbers of the two Villagers that can be given
_PRICES = frozenset(str(ATTRIBUTES[f"{each}_cost"]) for each in ("food", "wood", "gold", "stone"))
_TECH_PRICES = frozenset(f"cAttrMul{each}Cost" for each in ("Food", "Wood", "Gold", "Stone"))


@dataclass(frozen=True)
class Caps:
    """One number for each kind. `population` is the whole of it, with what a battle starts with."""

    resources: dict[str, int]
    population: int
    villagers: int
    line_of_sight: int
    discount_player: int
    discount_computer: int

    def most(self, effect: Effect, population: int) -> int | None:
        """Give the most that effects like this one may add up to, or nothing if there is no end to them.

        `population` is what the battle starts with.
        """
        if effect.do == "give" and effect.stat == "population_cap":
            return self.population - population
        if effect.do == "give":
            return self.resources.get(effect.stat)
        if effect.do == "start_units" and any("Villager" in each for each in effect.on):
            return self.villagers
        return self.line_of_sight if effect.do == "add" and effect.stat == "line_of_sight" else None


@cache
def load() -> Caps:
    """Read the caps."""
    raw = cast("dict[str, object]", json.loads(FILE.read_text(encoding="utf-8")))
    del raw["guess"]
    return Caps(**raw)  # pyright: ignore[reportArgumentType] the names are those of the class


def _sum_of(command: Command, caps: Caps, population: int) -> tuple[str, int] | None:
    """Name the sum that a command adds to and its end, if it has one."""
    if isinstance(command, Gift):
        return ("villagers", caps.villagers) if command.unit in VILLAGERS else None
    if command.effect == "cModResource" and command.what == "cAttributeAdd":
        if command.target == PLAYER_RESOURCES["population_cap"]:
            return ("population", caps.population - population)
        for name, most in caps.resources.items():
            if command.target == PLAYER_RESOURCES[name]:
                return (name, most)
    if command.effect == "cAddAttribute" and command.what == str(ATTRIBUTES["line_of_sight"]):
        return (f"sight {command.target}", caps.line_of_sight)
    return None


def _is_price_factor(command: Change) -> bool:
    return (command.effect == "cMulAttribute" and command.what in _PRICES) or (
        command.effect == "cModifyTech" and command.what in _TECH_PRICES
    )


def capped(commands: Sequence[Command], *, player: bool, population: int) -> list[Command]:
    """Give the commands with no sum past its end and no price below what a discount may leave of it.

    What comes in a later age is cut first. `population` is what the battle starts with.
    """
    caps = load()
    lowest = 1 - (caps.discount_player if player else caps.discount_computer) / 100
    sums: dict[str, float] = {}
    left: dict[tuple[str, int, str], float] = {}
    found = list(commands)
    for at, command in sorted(enumerate(found), key=lambda each: each[1].age):
        if total := _sum_of(command, caps, population):
            name, most = total
            before = sums.get(name, 0)
            value = command.count if isinstance(command, Gift) else command.value
            allowed = min(value, most - before)
            sums[name] = before + allowed
            if isinstance(command, Gift):
                found[at] = replace(command, count=int(max(0, allowed)))
            else:
                found[at] = replace(command, value=allowed)
        elif isinstance(command, Change) and _is_price_factor(command):
            key = (command.effect, command.target, command.what)
            before = left.get(key, 1.0)
            factor = max(command.value, lowest / before)
            left[key] = before * factor
            found[at] = replace(command, value=factor)
    return found
