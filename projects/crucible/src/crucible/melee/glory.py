"""The upgrades of the Glory Store, from `data/glory_store.json`: what each level gives, what it costs, and what a
battle does for those that were bought. They go to the player alone.

Only what the script of a battle can give is in the data. `values` says what each level gives in all. An upgrade
with `then` goes on past them, each level adding that much, up to the cap of its kind (`give/caps.py`). One without
ends with its last value, and can then be mastered once.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.battle import POPULATION
from crucible.civs.load import effect
from crucible.civs.load import load as catalogue
from crucible.civs.model import Effect
from crucible.give import caps
from crucible.give.commands import commands
from crucible.give.model import Command
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours

FILE = Path(__file__).parent / "data" / "glory_store.json"


@dataclass(frozen=True)
class Mastery:
    """What an upgrade that ends gives once more, at its highest."""

    name: str
    text: str
    price: int
    effects: tuple[Effect, ...]


@dataclass(frozen=True)
class Upgrade:
    """One upgrade. `gives` is what it does, without its number."""

    id: str
    name: str
    art: str
    text: str
    gives: Effect
    values: tuple[int, ...]
    prices: tuple[int, ...]
    then: int = 0  # what every level after those of `values` adds; 0: it ends there
    price_step: int = 0  # how much more each level after those of `prices` costs
    mastery: Mastery | None = None

    @property
    def top(self) -> int | None:
        """Give the highest level, or nothing for one that goes on for ever."""
        return None if self.then else len(self.values)

    def total(self, level: int) -> int:
        """Give what that many levels give in all."""
        if level <= 0:
            return 0
        found = self.values[min(level, len(self.values)) - 1] + self.then * max(0, level - len(self.values))
        most = caps.load().most(self.gives, POPULATION)
        return found if most is None else min(found, most)

    def price(self, level: int) -> int:
        """Give what it costs to go from a level to the next."""
        last = len(self.prices) - 1
        return self.prices[min(level, last)] + self.price_step * max(0, level - last)

    def said(self, level: int) -> str:
        """Say what the player has at a level, as he really gets it."""
        base = POPULATION if self.gives.stat == "population_cap" else 0
        return self.text.format(base + self.total(level))

    def effect(self, level: int) -> Effect:
        """Give what a battle does for that many levels."""
        total = self.total(level)
        if self.gives.do == "faster":
            return replace(self.gives, value=1 + total / 100)
        if self.gives.do in ("times", "techs_cost"):  # a price goes down, all else up
            less = self.gives.do == "techs_cost" or self.gives.stat.endswith("_cost")
            return replace(self.gives, value=1 + (-total if less else total) / 100)
        return replace(self.gives, value=total)


class _Mastery(TypedDict):
    name: str
    text: str
    price: int
    effects: list[dict[str, object]]


class _Upgrade(TypedDict):
    id: str
    name: str
    art: str
    text: str
    gives: dict[str, object]
    values: list[int]
    prices: list[int]
    then: NotRequired[int]
    price_step: NotRequired[int]
    mastery: NotRequired[_Mastery]


def _upgrade(raw: _Upgrade) -> Upgrade:
    mastery = raw.get("mastery")
    return Upgrade(
        raw["id"],
        raw["name"],
        raw["art"],
        raw["text"],
        effect(raw["gives"]),
        tuple(raw["values"]),
        tuple(raw["prices"]),
        raw.get("then", 0),
        raw.get("price_step", 0),
        Mastery(mastery["name"], mastery["text"], mastery["price"], tuple(map(effect, mastery["effects"])))
        if mastery
        else None,
    )


@cache
def upgrades() -> Mapping[str, Upgrade]:
    """Give every upgrade by its id, in the order of the data."""
    raw = cast("dict[str, list[_Upgrade]]", json.loads(FILE.read_text(encoding="utf-8")))
    return {each["id"]: _upgrade(each) for each in raw["upgrades"]}


def level(save: Save, upgrade: Upgrade) -> int:
    """Give the level that the save has of an upgrade, never more than there is."""
    found = max(0, save.upgrades.get(upgrade.id, 0))
    return found if upgrade.top is None else min(found, upgrade.top)


def cost(save: Save, upgrade: Upgrade) -> int | None:
    """Give the price of the next thing to buy of an upgrade, or nothing when there is no more."""
    at = level(save, upgrade)
    if at != upgrade.top:  # an endless one stops where the cap of its kind is
        return None if upgrade.then and upgrade.total(at + 1) == upgrade.total(at) else upgrade.price(at)
    return None if upgrade.mastery is None or upgrade.id in save.mastered else upgrade.mastery.price


def buy(save: Save, name: str) -> Save:
    """Pay Glory for the next level of an upgrade, or at its highest for its mastery.

    Raises:
        RefusedError: there is no such upgrade, nothing more of it, or not the Glory for it.
    """
    upgrade = upgrades().get(name)
    if upgrade is None:
        raise RefusedError("There is no such upgrade.")
    price = cost(save, upgrade)
    if price is None:
        raise RefusedError(f"{upgrade.name} has nothing more to give.")
    have = save.purse.get("glory", 0)
    if have < price:
        raise RefusedError(f"{upgrade.name} costs {price} Glory, and you have {have}.")
    purse = {**save.purse, "glory": have - price}
    at = level(save, upgrade)
    if at == upgrade.top:
        return replace(save, purse=purse, mastered=(*save.mastered, name))
    return replace(save, purse=purse, upgrades={**save.upgrades, name: at + 1})


def effects(save: Save) -> tuple[Effect, ...]:
    """Give what a battle does for everything that was bought."""
    found: list[Effect] = []
    for upgrade in upgrades().values():
        if at := level(save, upgrade):
            found.append(upgrade.effect(at))
        if upgrade.mastery and upgrade.id in save.mastered:
            found += upgrade.mastery.effects
    return tuple(found)


def with_upgrades(mine: Yours, save: Save) -> Yours:
    """Add what was bought to what the player takes into a battle."""
    found: list[Command] = [command for each in effects(save) for command in commands(catalogue(), each)]
    return replace(mine, commands=(*mine.commands, *found))
