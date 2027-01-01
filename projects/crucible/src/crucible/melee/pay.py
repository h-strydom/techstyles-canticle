"""What a battle pays, as a list of rewards.

Every enemy who fell pays one draw: Glory, shards of his civilization or an item. That holds for a lost battle too.
A win pays two draws more, and one of those is surely shards or an item. Crowns come from finished runs of the
Crucible only. How much a draw of Glory or shards is follows the worth: a fallen enemy pays his share of the
battle's, and each of the two on top what the strongest enemy would be worth alone. So one more enemy never pays
less, also when the enemies fight each other. The same battle always pays the same, so loading it again gains nothing.
"""

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from crucible.civs.origins import origins
from crucible.melee.model import Item, Rolled
from crucible.melee.prices import Prices
from crucible.melee.worth import worth
from crucible.record import Record


@dataclass(frozen=True)
class Reward(Record):
    """So much of one thing. Shards are of one civilization, and those of kind `region` of one region."""

    kind: str
    amount: int
    civ: str = ""
    item: Item | None = None
    by: int | None = None  # the place of the enemy who fell and paid it; None for what comes on top
    sure: bool = False  # one that was promised to be an item, so it is drawn as such


def _with_potential(rolled: Rolled, prices: Prices, weights: Mapping[str, int]) -> dict[str, int]:
    """Give more weight to an item for each level of Potential."""
    return {**weights, "item": weights["item"] + prices.item_per_potential * rolled.potential}


def draw_weights(rolled: Rolled, prices: Prices) -> dict[str, int]:
    """Say how often each kind comes, when a fallen enemy of this battle pays."""
    return _with_potential(rolled, prices, prices.draw)


def _alone(rolled: Rolled, prices: Prices) -> float:
    """Weigh the battle as if the strongest enemy were the only one."""
    return max(worth(replace(rolled, enemies=(enemy,)), prices) for enemy in rolled.enemies)


def _regional(found: Reward, rolled: Rolled, prices: Prices, what: str) -> Reward:
    """Let some draws of Shards count for any civilization of the region instead."""
    origin = origins().get(found.civ) if found.kind == "shards" else None
    split = _random(rolled, f"{what}:region")  # leaves what is drawn as it was
    if origin is None or split.random() >= prices.region_chance:  # made-up battles have civilizations of no region
        return found
    return replace(found, kind="region", civ=origin.region)


def _drawn(  # noqa: PLR0913 what one draw is made of, each named
    rolled: Rolled, prices: Prices, weights: Mapping[str, int], rng: random.Random, *, civ: str, value: float
) -> Reward:
    kind = rng.choices(list(weights), list(weights.values()))[0]
    if kind == "item":
        return Reward(kind, 1, civ, item=Item(rng.randrange(1, 10**9), rolled.difficulty, rolled.potential))
    rate = prices.glory if kind == "glory" else prices.shards
    amount = max(1, math.floor(value * rate))
    return Reward(kind, amount, civ if kind == "shards" else "")


def _random(rolled: Rolled, what: str) -> random.Random:
    return random.Random(f"{rolled.seed}:{rolled.number}:pay:{what}")


def lost(rolled: Rolled, prices: Prices, *, defeated: Sequence[bool] = (), more: Sequence[int] = ()) -> list[Reward]:
    """Pay what the fallen enemies pay. `defeated` says for each enemy whether he fell.

    `more` names the places of those who pay another draw, once for each time that they stand in it.
    """
    weights = draw_weights(rolled, prices)
    share = worth(rolled, prices) / len(rolled.enemies)
    found: list[Reward] = []
    for place, (enemy, fell) in enumerate(zip(rolled.enemies, defeated, strict=False)):
        if not fell:
            continue
        for extra in range(1 + more.count(place)):
            what = f"{place}:{extra}" if extra else str(place)
            drawn = _drawn(rolled, prices, weights, _random(rolled, what), civ=enemy.civ, value=share)
            found.append(_regional(replace(drawn, by=place), rolled, prices, what))
    return found


def won(rolled: Rolled, prices: Prices, *, dry: int = 0, more: Sequence[int] = ()) -> list[Reward]:
    """Pay a win. `dry` counts the wins in a row before this one without an item."""
    sure = _with_potential(rolled, prices, prices.win_sure)
    if dry >= prices.item_certain_after:
        sure = {"item": 1}
    found = lost(rolled, prices, defeated=[True] * len(rolled.enemies), more=more)
    for what, weights in (("sure", sure), ("more", draw_weights(rolled, prices))):
        rng = _random(rolled, what)
        civ = rng.choice(rolled.enemies).civ
        drawn = _drawn(rolled, prices, weights, rng, civ=civ, value=_alone(rolled, prices))
        drawn = replace(drawn, sure=what == "sure" and dry >= prices.item_certain_after)
        found.append(_regional(drawn, rolled, prices, what))
    return found
