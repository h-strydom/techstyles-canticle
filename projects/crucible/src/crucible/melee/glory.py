"""The upgrades of the Glory Store, from `data/glory_store.json`: what each level gives, what it costs, and what a
battle does for those that were bought. They go to the player alone.

`values` says what each level gives in all, on top of `base`. An upgrade with `then` goes on past them, each level
adding that much, up to the cap of its kind (`give/caps.py`). One without ends with its last value, and can then be
mastered once. An upgrade, or its mastery, is for sale when the battle can give it (decision 0078). `seen` names what
proves that in the game, and is missing where no match has shown it yet.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.achievements import buffs
from crucible.battle import POPULATION
from crucible.civs.load import effect
from crucible.civs.load import shipped as catalogue
from crucible.civs.model import Effect
from crucible.give import caps
from crucible.give.commands import ELSEWHERE, commands
from crucible.give.model import Command
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours

FILE = Path(__file__).parent / "data" / "glory_store.json"


@dataclass(frozen=True)
class Mastery:
    """What an upgrade that ends gives once more, at its highest.

    `builds` are your buildings and `wild` what belongs to nobody, both put on the map near your Town Center.
    """

    name: str
    text: str
    price: int
    effects: tuple[Effect, ...]
    builds: tuple[str, ...] = ()
    wild: tuple[str, ...] = ()
    why_not: str = ""
    seen: str = ""

    @property
    def can_be_given(self) -> bool:
        """Say whether a battle can give it."""
        return bool(self.effects or self.builds or self.wild)


@dataclass(frozen=True)
class Upgrade:
    """One upgrade. `gives` is what it does, without its number, and `builds` the building that each level adds.

    With `allies`, it and its mastery go to your allies and not to you.
    """

    id: str
    name: str
    art: str
    text: str
    gives: tuple[Effect, ...]
    values: tuple[int, ...]
    prices: tuple[int, ...]
    base: int = 0  # what a battle starts with anyway
    builds: tuple[str, ...] = ()
    then: int = 0  # what every level after those of `values` adds; 0: it ends there
    price_growth: float = 1.0  # how each price after those of `prices` grows from the one before
    why_not: str = ""
    seen: str = ""
    mastery: Mastery | None = None
    allies: bool = False

    @property
    def can_be_given(self) -> bool:
        """Say whether a battle can give it."""
        return bool(self.gives or self.builds)

    @property
    def top(self) -> int | None:
        """Give the highest level, or nothing for one that goes on for ever."""
        return None if self.then else len(self.values)

    def total(self, level: int) -> int:
        """Give what that many levels give in all."""
        if level <= 0:
            return 0
        found = self.values[min(level, len(self.values)) - 1] + self.then * max(0, level - len(self.values))
        most = caps.load().most(self.gives[0], POPULATION) if self.gives else None
        return found if most is None else min(found, most)

    def price(self, level: int) -> int:
        """Give what it costs to go from a level to the next."""
        past = level - (len(self.prices) - 1)
        if past <= 0:
            return self.prices[level]
        return round(self.prices[-1] * self.price_growth**past / 5) * 5

    def said(self, level: int, more: int = 0) -> str:
        """Say what the player has at a level, as he really gets it: `more` is what achievements add."""
        if self.builds:
            return self.text.format(", ".join(self.builds[: self.total(level)]))
        return self.text.format(self.base + self.total(level) + more)

    def every(self) -> str:
        """Say what every level comes to, or for one without an end what every further level adds."""
        sign = "%" if "{}%" in self.text else ""
        if self.then:
            return f"+{self.then}{sign}"
        found = self.builds or tuple(f"{self.base + value}{sign}" for value in self.values)
        return " · ".join(found)

    def effects(self, level: int, more: int = 0) -> tuple[Effect, ...]:
        """Give what the script does for that many levels, and `more` on top."""
        total = self.total(level) + more
        return tuple(_at(each, total) for each in self.gives) if total > 0 else ()


def _at(gives: Effect, total: int) -> Effect:
    """Put a number into what an upgrade does. A price and the time to build go down, all else goes up."""
    if gives.do == "faster":
        return replace(gives, value=1 + total / 100)
    if gives.do == "techs_time":
        return replace(gives, value=1 / (1 + total / 100))
    if gives.do in ("times", "player_times"):
        less = gives.stat == "train_time" or gives.stat.endswith("_cost")
        return replace(gives, value=1 + (-total if less else total) / 100)
    return replace(gives, value=total)


def _castle_trains() -> tuple[str, ...]:
    """Name everything that a Castle trains: its units with an Elite form, the Trebuchet and the Petard."""
    found = catalogue()
    castle = found.things["Castle"]
    units = [name for name, elite in found.elites.items() if elite.at in castle]
    elites = [f"Elite {name}" for name in units if f"Elite {name}" in found.things]
    return (*units, *elites, *found.groups["trebuchets"].things, "Petard")


def _other_buildings() -> tuple[str, ...]:
    """Name every building that is no fortification and trains no army."""
    found = catalogue()
    buildings = {each.ID for each in BuildingInfo}
    apart = {
        name for group in ("castles", "towers", "walls", "military_buildings") for name in found.groups[group].things
    }
    return tuple(n for n, numbers in found.things.items() if n and n not in apart and buildings.intersection(numbers))


# Targets of an upgrade that follow from the data of the game.
_DERIVED = {"@castle_trains": _castle_trains, "@other_buildings": _other_buildings}


def _effect(raw: dict[str, object]) -> Effect:
    found = effect(raw)
    on = tuple(name for target in found.on for name in (_DERIVED[target]() if target in _DERIVED else (target,)))
    return replace(found, on=on)


class _Mastery(TypedDict):
    name: str
    text: str
    price: int
    effects: list[dict[str, object]]
    builds: NotRequired[list[str]]
    wild: NotRequired[list[str]]
    why_not: NotRequired[str]
    seen: NotRequired[str]


class _Upgrade(TypedDict):
    id: str
    name: str
    art: str
    text: str
    gives: list[dict[str, object]]
    values: list[int]
    prices: list[int]
    base: NotRequired[int]
    builds: NotRequired[list[str]]
    then: NotRequired[int]
    price_growth: NotRequired[float]
    why_not: NotRequired[str]
    seen: NotRequired[str]
    mastery: NotRequired[_Mastery]
    allies: NotRequired[bool]


def _mastery(raw: _Mastery) -> Mastery:
    return Mastery(
        raw["name"],
        raw["text"],
        raw["price"],
        tuple(map(_effect, raw["effects"])),
        tuple(raw.get("builds", ())),
        tuple(raw.get("wild", ())),
        raw.get("why_not", ""),
        raw.get("seen", ""),
    )


def _upgrade(raw: _Upgrade) -> Upgrade:
    mastery = raw.get("mastery")
    return Upgrade(
        raw["id"],
        raw["name"],
        raw["art"],
        raw["text"],
        tuple(map(_effect, raw["gives"])),
        tuple(raw["values"]),
        tuple(raw["prices"]),
        raw.get("base", 0),
        tuple(raw.get("builds", ())),
        raw.get("then", 0),
        raw.get("price_growth", 1.0),
        raw.get("why_not", ""),
        raw.get("seen", ""),
        _mastery(mastery) if mastery else None,
        raw.get("allies", False),
    )


@cache
def upgrades() -> Mapping[str, Upgrade]:
    """Give every upgrade by its id, in the order of the data."""
    raw = cast("dict[str, list[_Upgrade]]", json.loads(FILE.read_text(encoding="utf-8")))
    return {each["id"]: _upgrade(each) for each in raw["upgrades"]}


def earned(save: Save) -> buffs.Bonus:
    """Give what the accepted achievements of a save add."""
    return buffs.bonus(save)


def level(save: Save, upgrade: Upgrade) -> int:
    """Give the level that the save has of an upgrade, never more than there is."""
    found = max(0, save.upgrades.get(upgrade.id, 0))
    return found if upgrade.top is None else min(found, upgrade.top)


def offered(save: Save) -> tuple[Upgrade, ...]:
    """Give the upgrades of the store's page: those for sale, and those that the save already has."""
    return tuple(each for each in upgrades().values() if each.can_be_given or level(save, each))


def cost(save: Save, upgrade: Upgrade) -> int | None:
    """Give the price of the next thing to buy of an upgrade, or nothing when there is no more."""
    at = level(save, upgrade)
    if at != upgrade.top:
        if not upgrade.can_be_given:
            return None
        # an endless one stops where the cap of its kind is
        return None if upgrade.then and upgrade.total(at + 1) == upgrade.total(at) else upgrade.price(at)
    mastery = upgrade.mastery
    if mastery is None or upgrade.id in save.mastered or not mastery.can_be_given:
        return None
    return mastery.price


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


def with_upgrades(mine: Yours, save: Save, worn: tuple[Effect, ...] = ()) -> Yours:
    """Add what was bought and earned to what the player takes into a battle, with the effects of what is `worn`.

    An effect that no command of the script does goes on as an effect, for the one who writes the scenario.
    """
    found: list[Effect] = []
    builds: list[str] = []
    wild: list[str] = []
    for_allies: list[Effect] = []
    won = earned(save)
    found += won.effects
    for upgrade in upgrades().values():
        at, more = level(save, upgrade), won.upgrades.get(upgrade.id, 0)
        given = for_allies if upgrade.allies else found
        given += upgrade.effects(at, more)
        if at:
            builds += upgrade.builds[: upgrade.total(at)]
        if upgrade.mastery and upgrade.id in save.mastered:
            given += upgrade.mastery.effects
            builds += upgrade.mastery.builds
            wild += upgrade.mastery.wild
    added: list[Command] = [command for each in found for command in commands(catalogue(), each)]
    effects = (*worn, *(each for each in found if each.do in ELSEWHERE))
    return replace(
        mine,
        commands=(*mine.commands, *added),
        builds=tuple(builds),
        wild=tuple(wild),
        effects=effects,
        for_allies=tuple(for_allies),
    )
