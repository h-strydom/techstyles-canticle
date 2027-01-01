"""The upgrades of the Crown Shop, from `data/crown_shop.json`: what is sold, what it costs, and what it does where
no other module says it.

The level of each stands in `Save.upgrades` under its id. What a level opens is said where it is used: for your
civilizations in `complexity/allowed.py` and `mixing/have.py`, for a run in `run/data/run.json`, under the same ids.
What it does in a battle stands in the data.

One that works outside the battle only is sold as it is. Every other one is sold when `seen` names what proves it
in the game. With made-up data all that a battle can be given is sold, to try the page.
"""

import json
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.civs.load import effect
from crucible.civs.load import shipped as catalogue
from crucible.civs.model import Effect
from crucible.goals import CONQUER
from crucible.melee import glory, items
from crucible.melee.items import Item, Listed
from crucible.melee.model import Rolled
from crucible.melee.pool import Opponent
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours, yours
from crucible.mixing.have import main_civ, owned
from crucible.mixing.stock import Stock

FILE = Path(__file__).parent / "data" / "crown_shop.json"
TABS = {"civs": "Your civilisations", "runs": "Crucible runs", "battle": "In battle"}
REFUNDS = "second_thoughts"
_REFUNDED = (50, 75, 100)  # percent, by the level of Second Thoughts
_KINDRED = "kindred_banners"
_POCKETS = "deep_pockets"


@dataclass(frozen=True)
class Upgrade:
    """One upgrade. `levels` says what each gives, `effects` and `builds` what a battle is given at each."""

    id: str
    tab: str
    name: str
    art: str
    prices: tuple[int, ...]
    levels: tuple[str, ...]
    outside: bool = False
    needs: str = ""
    effects: tuple[tuple[Effect, ...], ...] = ()
    builds: tuple[tuple[str, ...], ...] = ()
    why_not: str = ""
    seen: str = ""

    @property
    def top(self) -> int:
        """Give the highest level."""
        return len(self.levels)


@dataclass(frozen=True)
class Usable:
    """What has to be there for some upgrades to give anything: the pieces that were seen, and the items."""

    stock: Stock | None = None
    items: tuple[Item, ...] = ()

    def has(self, needs: str) -> bool:
        """Say whether there is what an upgrade needs."""
        if not needs:
            return True
        if needs == "items":
            return len(self.items) > 1
        stock = self.stock
        if stock is None:
            return False
        pieces = stock.catalogue.pieces
        kind, _, slot = needs.partition(":")
        if kind == "higher":
            # A higher version costs complexity only where it is borrowed, which takes a piece that can leave.
            return bool(stock.removable) and any(version != "normal" for _, version in stock.offered)
        found = stock.removable if kind == "removable" else {key for key, _ in stock.offered}
        return any(not slot or pieces[key].slot == slot for key in found)


class _Upgrade(TypedDict):
    id: str
    tab: str
    name: str
    art: str
    prices: list[int]
    levels: list[str]
    outside: NotRequired[bool]
    needs: NotRequired[str]
    effects: NotRequired[list[list[dict[str, object]]]]
    builds: NotRequired[list[list[str]]]
    why_not: NotRequired[str]
    seen: NotRequired[str]


def _military(melee: bool) -> tuple[str, ...]:
    """Name the military units that have a melee attack, or a pierce attack, from the data of the game."""
    found = catalogue()
    # 9 is the attribute of attacks, 4 the class of melee and 3 that of pierce; `lacks.json` holds who has none.
    without = set(found.lacks.get(f"9:{4 if melee else 3}", ()))
    units = found.groups["all_military"].things
    return tuple(name for name in units if not set(found.things[name]) <= without)


def _effect(raw: dict[str, object]) -> Effect:
    found = effect(raw)
    derived = {"@melee_military": True, "@ranged_military": False}
    on = tuple(n for name in found.on for n in (_military(derived[name]) if name in derived else (name,)))
    return replace(found, on=on)


def _upgrade(raw: _Upgrade) -> Upgrade:
    return Upgrade(
        raw["id"],
        raw["tab"],
        raw["name"],
        raw["art"],
        tuple(raw["prices"]),
        tuple(raw["levels"]),
        raw.get("outside", False),
        raw.get("needs", ""),
        tuple(tuple(map(_effect, level)) for level in raw.get("effects", ())),
        tuple(map(tuple, raw.get("builds", ()))),
        raw.get("why_not", ""),
        raw.get("seen", ""),
    )


@cache
def upgrades() -> Mapping[str, Upgrade]:
    """Give every upgrade by its id, in the order of the data."""
    raw = cast("dict[str, list[_Upgrade]]", json.loads(FILE.read_text(encoding="utf-8")))
    return {each["id"]: _upgrade(each) for each in raw["upgrades"]}


def level(save: Save, upgrade: str) -> int:
    """Give the level that the save has of an upgrade, never more than there is."""
    return min(max(save.upgrades.get(upgrade, 0), 0), upgrades()[upgrade].top)


def for_sale(upgrade: Upgrade, usable: Usable, *, sample: bool = False) -> bool:
    """Say whether it is sold."""
    if upgrade.why_not:
        return False
    return sample or (bool(upgrade.outside or upgrade.seen) and usable.has(upgrade.needs))


def offered(save: Save, usable: Usable, *, sample: bool = False) -> tuple[Upgrade, ...]:
    """Give the upgrades of the shop's page: those for sale, and those that the save already has."""
    found = upgrades().values()
    return tuple(each for each in found if for_sale(each, usable, sample=sample) or level(save, each.id))


def cost(save: Save, upgrade: Upgrade, usable: Usable, *, sample: bool = False) -> int | None:
    """Give the price of the next level, or nothing when there is no more."""
    at = level(save, upgrade.id)
    if at == upgrade.top or not for_sale(upgrade, usable, sample=sample):
        return None
    return upgrade.prices[at]


def buy(save: Save, name: str, usable: Usable, *, sample: bool = False) -> Save:
    """Pay Crowns for the next level of an upgrade.

    Raises:
        RefusedError: there is no such upgrade, nothing more of it, or not the Crowns for it.
    """
    upgrade = upgrades().get(name)
    if upgrade is None:
        raise RefusedError("There is no such upgrade.")
    price = cost(save, upgrade, usable, sample=sample)
    if price is None:
        raise RefusedError(f"{upgrade.name} has nothing more to give.")
    have = save.purse.get("crowns", 0)
    if have < price:
        raise RefusedError(f"{upgrade.name} costs {price} Crowns, and you have {have}.")
    purse = {**save.purse, "crowns": have - price}
    return replace(save, purse=purse, upgrades={**save.upgrades, name: level(save, name) + 1})


def _spent(save: Save) -> int:
    """Count the Glory that stands in the Glory Store."""
    found = 0
    for upgrade in glory.upgrades().values():
        found += sum(upgrade.price(each) for each in range(glory.level(save, upgrade)))
        if upgrade.mastery and upgrade.id in save.mastered:
            found += upgrade.mastery.price
    return found


def refund_of(save: Save) -> int:
    """Give the Glory that Second Thoughts would pay back now, or 0. Each level allows it once."""
    at = level(save, REFUNDS)
    return _spent(save) * _REFUNDED[at - 1] // 100 if at > save.refunded else 0


def refund(save: Save) -> Save:
    """Take back the whole Glory Store for a part of the Glory that was paid.

    Raises:
        RefusedError: no level allows it, or nothing was bought there.
    """
    amount = refund_of(save)
    if not amount:
        raise RefusedError("There is nothing to refund.")
    mine = glory.upgrades()
    return replace(
        save,
        purse={**save.purse, "glory": save.purse.get("glory", 0) + amount},
        upgrades={name: each for name, each in save.upgrades.items() if name not in mine},
        mastered=tuple(name for name in save.mastered if name not in mine),
        refunded=level(save, REFUNDS),
    )


def with_crowns(mine: Yours, save: Save) -> Yours:
    """Add what the Crown upgrades give to what the player takes into a battle. Call it after what else he has."""
    effects: list[Effect] = []
    builds: list[str] = []
    for upgrade in upgrades().values():
        if at := level(save, upgrade.id):
            effects += upgrade.effects[at - 1] if upgrade.effects else ()
            builds += upgrade.builds[at - 1] if upgrade.builds else ()
    return replace(mine, effects=(*mine.effects, *effects), builds=(*mine.builds, *builds))


def listed(save: Save) -> Listed:
    """Give the items, with as many slots as the player has."""
    found = items.load()
    slots = found.rules.slots + level(save, _POCKETS)
    return replace(found, rules=replace(found.rules, slots=slots))


def _kindred(save: Save) -> list[str]:
    """Name the civilizations of yours that an ally can play: all but the one that you play."""
    if not level(save, _KINDRED):
        return []
    return sorted(owned(save.mixing) - {main_civ(save.mixing)})


def with_kindred(found: Rolled, save: Save, computers: Sequence[Opponent]) -> Rolled:
    """Let the ally of a rolled battle play one of your civilizations.

    It passes what the roll asks of an ally: seen with a computer, with the battle's globals and goal, and no enemy's.
    """
    needed = {each.id for each in found.globals} | {found.goal} - {CONQUER.id}
    against = {each.civ for each in found.enemies}
    mine = set(_kindred(save)) - against
    fit = sorted(each.civ for each in computers if each.civ in mine and needed <= set(each.seen))
    if not found.ally or not fit:
        return found
    return replace(found, ally=random.Random(f"{found.seed}:kindred").choice(fit))


def ally_of(found: Rolled, save: Save, stock: Stock | None) -> Yours | None:
    """Give your version of the civilization that the ally plays, if it is one of yours."""
    if found.ally not in _kindred(save):
        return None
    return yours(replace(save.mixing, civ=found.ally, main=found.ally), stock)
