"""Which wild Boons a run can be offered, and the two that are rules of the run alone.

Greedy and Trade-In do nothing in the game, so no match can show them and they are not in the pool.

Boons that spoil one another are offered together: choosing well is part of the game. A Boon is left out only where
the player's civilization has nothing it is about, or where with it he could not play or win at all.
"""

import json
from collections.abc import Iterable, Sequence
from functools import cache
from pathlib import Path
from typing import cast

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give.later import own_units
from crucible.melee.model import Kind
from crucible.melee.pool import Modifier
from crucible.melee.yours import Yours, castle_units

GREEDY, TRADE_IN = "greedy", "trade_in"
RULE_BOONS = (GREEDY, TRADE_IN)


@cache
def rule_boons() -> tuple[Modifier, ...]:
    """Give the wild Boons that change the run and not the battle."""
    text = (Path(__file__).parent / "data" / "boons.json").read_text(encoding="utf-8")
    raw = cast("list[dict[str, str]]", json.loads(text))
    return tuple(
        Modifier(each["id"], each["name"], Kind.BOON, 1, wild=True, gives=each["gives"], costs=each["costs"])
        for each in raw
    )


def _names(catalogue: Catalogue, names: Iterable[str]) -> frozenset[str]:
    found: list[str] = []
    for name in names:
        found += catalogue.groups[name[1:]].things if name.startswith("@") else [name]
    return frozenset(found)


def trainable(catalogue: Catalogue, mine: Yours, names: Sequence[str]) -> bool:
    """Say whether your civilization can train one of these, with what stands in its unit slot."""
    own = own_units(catalogue, mine.civ)
    castle = frozenset(castle_units(mine) or own)
    gone = frozenset(own) - castle
    wanted = _names(catalogue, names) - gone
    return any(name in castle or mine.civ in catalogue.rare.get(name, (mine.civ,)) for name in wanted)


def _fits(catalogue: Catalogue, boon: Modifier, mine: Yours) -> bool:
    """Say whether your civilization has what a Boon is about."""
    if any(each.do == "peoples_guard" for each in boon.effects):
        gold = catalogue.costs.get("things", {}).get("gold", [])
        return any(name in gold for name in castle_units(mine) or own_units(catalogue, mine.civ))
    return not boon.needs or trainable(catalogue, mine, boon.needs)


def leaves_a_way(catalogue: Catalogue, effects: Iterable[Effect]) -> bool:
    """Say whether soldiers of some kind can still be trained, with which every goal can be reached."""
    off = _names(catalogue, (name for each in effects if each.do in ("keep_off", "forbid") for name in each.on))
    trained_in = {"Barracks": "@barracks_units", "Archery Range": "@archery_range_units", "Stable": "@stable_units"}
    off |= _names(catalogue, (group for building, group in trained_in.items() if building in off))
    return not _names(catalogue, ("@all_military",)) <= off


def offerable(
    catalogue: Catalogue, boon: Modifier, hand: Sequence[Modifier], mine: Yours, *, at_the_highest: bool
) -> bool:
    """Say whether a Boon can be in a pick, with these Boons in hand."""
    if boon.id == GREEDY:
        return not at_the_highest  # there is no price to pay there
    if boon.id == TRADE_IN:
        return bool(hand)
    effects = [each for held in (*hand, boon) for each in held.effects]
    return _fits(catalogue, boon, mine) and leaves_a_way(catalogue, effects)
