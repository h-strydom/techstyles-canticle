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

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.civs.load import shipped as catalogue
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES, PLAYER_RESOURCES
from crucible.give.model import Change, Command, Gift, Lasting

FILE = Path(__file__).parent / "data" / "caps.json"
VILLAGERS = (83, 293)  # the game's numbers of the two Villagers that can be given
_VILLAGER_CLASS = 904  # its number of the class of all Villagers
_PRICES = frozenset(str(ATTRIBUTES[f"{each}_cost"]) for each in ("food", "wood", "gold", "stone"))
_TECH_PRICES = frozenset(f"cAttrMul{each}Cost" for each in ("Food", "Wood", "Gold", "Stone"))


@dataclass(frozen=True)
class Caps:
    """One number for each kind. `population` is the whole of it, with what a battle starts with.

    The last four are percents: of a price, of the time that a building takes, and of the speed of traders.
    """

    resources: dict[str, int]
    villagers: int | None
    population: int
    discount_player: int
    discount_computer: int
    build_time_saved: int
    faster_trade: int
    free: list[str]  # buildings that may cost nothing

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
        return None


@cache
def load() -> Caps:
    """Read the caps."""
    raw = cast("dict[str, object]", json.loads(FILE.read_text(encoding="utf-8")))
    del raw["guess"]
    return Caps(**raw)  # pyright: ignore[reportArgumentType] the names are those of the class


@cache
def _buildings() -> frozenset[int]:
    return frozenset(each.ID for each in BuildingInfo)


@cache
def _traders() -> frozenset[int]:
    found = catalogue()
    return frozenset(number for name in found.groups["trade_units"].things for number in found.things[name])


def _end(caps: Caps, *, player: bool) -> float:
    """Give what a price may be lowered to, as a factor on it."""
    return 1 - (caps.discount_player if player else caps.discount_computer) / 100


def further(part: float, commands: Sequence[Command], *, player: bool) -> float:
    """Give the factor that a further cut of the Villagers' food price to `part` of it may take.

    With the factors that these commands already hold, it stays within what all discounts may come to.
    """
    food = str(ATTRIBUTES["food_cost"])
    held = dict.fromkeys((*VILLAGERS, _VILLAGER_CLASS), 1.0)
    for each in (command for command in commands if isinstance(command, Change)):
        if each.effect == "cMulAttribute" and each.what == food and each.target in held:
            held[each.target] *= each.value
    lowest = min(held[each] for each in VILLAGERS) * held[_VILLAGER_CLASS]
    return min(1.0, max(part, _end(load(), player=player) / lowest)) if lowest else 1.0


def _numbers_of(names: list[str]) -> frozenset[int]:
    return frozenset(number for name in names for number in catalogue().things[name])


def _work(commands: Sequence[Command], caps: Caps) -> dict[int, float]:
    """Give how much faster each builder and trader works, all their factors together and no more than the end."""
    most = dict.fromkeys(_numbers_of(["Builder"]), 1 / (1 - caps.build_time_saved / 100))
    most |= dict.fromkeys(_traders(), 1 + caps.faster_trade / 100)
    found: dict[int, float] = {}
    works = str(ATTRIBUTES["work_rate"])
    for each in (command for command in commands if isinstance(command, Change) and not command.uncapped):
        if each.effect == "cMulAttribute" and each.what == works and each.target in most:
            found[each.target] = min(found.get(each.target, 1.0) * each.value, most[each.target])
    return found


def _sum_of(command: Command, caps: Caps, population: int) -> tuple[str, int] | None:
    """Name the sum that a command adds to and its end, if it has one."""
    if isinstance(command, Gift):
        limited = command.unit in VILLAGERS and caps.villagers is not None
        return ("villagers", cast("int", caps.villagers)) if limited else None
    if not isinstance(command, Change):
        return None
    if command.effect == "cModResource" and command.what == "cAttributeAdd":
        if command.target == PLAYER_RESOURCES["population_cap"]:
            return ("population", caps.population - population)
        for name, most in caps.resources.items():
            if command.target == PLAYER_RESOURCES[name]:
                return (name, most)
    return None


def _speed_ends(command: Change, caps: Caps, work: dict[int, float]) -> tuple[float, float] | None:
    """Give the ends of what makes a building go up or a trader go faster. Who works faster has used a part."""
    if command.what == str(ATTRIBUTES["work_rate"]):
        if command.target in _numbers_of(["Builder"]):
            return (0.0, 1 / (1 - caps.build_time_saved / 100))
        return (0.0, 1 + caps.faster_trade / 100) if command.target in _traders() else None
    if command.what == str(ATTRIBUTES["train_time"]) and command.target in _buildings():
        builder = max((work.get(number, 1.0) for number in _numbers_of(["Builder"])), default=1.0)
        return ((1 - caps.build_time_saved / 100) * builder, float("inf"))
    if command.what == str(ATTRIBUTES["speed"]) and command.target in _traders():
        return (0.0, (1 + caps.faster_trade / 100) / work.get(command.target, 1.0))
    return None


def _ends_of(command: Change, caps: Caps, work: dict[int, float], *, player: bool) -> tuple[float, float] | None:
    """Give the lowest and the highest that all factors on the same number may come to, if it has an end."""
    cheaper = (_end(caps, player=player), float("inf"))
    if command.effect == "cModifyTech":
        return cheaper if command.what in _TECH_PRICES else None
    if command.effect != "cMulAttribute":
        return None
    if command.what in _PRICES:
        return None if command.target in _numbers_of(caps.free) else cheaper
    return _speed_ends(command, caps, work)


def capped(commands: Sequence[Command], *, player: bool, population: int) -> list[Command]:
    """Give the commands with no sum past its end and no factor past what all of them may come to.

    What comes in a later age is cut first. `population` is what the battle starts with.
    """
    caps = load()
    sums: dict[str, float] = {}
    factors: dict[tuple[str, int, str], float] = {}
    found = list(commands)
    work = _work(found, caps)
    for at, command in sorted(enumerate(found), key=lambda each: each[1].age):
        if not isinstance(command, Lasting) and (total := _sum_of(command, caps, population)):
            name, most = total
            before = sums.get(name, 0)
            value = command.count if isinstance(command, Gift) else command.value
            allowed = min(value, most - before)
            sums[name] = before + allowed
            if isinstance(command, Gift):
                found[at] = replace(command, count=int(max(0, allowed)))
            else:
                found[at] = replace(command, value=allowed)
        # What is made free stays free: the end is on discounts, and a factor of 0 is none.
        elif (
            isinstance(command, Change)
            and command.value != 0
            and not command.uncapped
            and (ends := _ends_of(command, caps, work, player=player))
        ):
            key = (command.effect, command.target, command.what)
            before = factors.get(key, 1.0)
            factor = min(max(command.value, ends[0] / before), ends[1] / before)
            factors[key] = before * factor
            found[at] = replace(command, value=factor)
    return found
