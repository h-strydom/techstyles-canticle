"""What a battle pays, as a list of rewards. A new kind of reward is one more function in `KINDS`.

A win pays by the worth of the battle. A loss pays for how far you broke each enemy, and less than the win. Giving
up must never be the fastest way to earn: next to nothing broken pays nothing, the pay rises faster than what was
broken, and as long as fewer than half fell it stays under half of what winning a plain duel pays. An enemy fell for
you when he is defeated and you broke much of him yourself: whom others beat, or who resigned untouched, did not.
"""

import math
import random
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from crucible.civs.origins import origins
from crucible.melee.model import Item, Rolled
from crucible.melee.prices import Prices
from crucible.melee.worth import worth


@dataclass(frozen=True)
class Reward:
    """So much of one thing. Shards are of one civilization, and those of kind `region` of one region."""

    kind: str
    amount: int
    civ: str = ""
    item: Item | None = None


Kind = Callable[[Rolled, float, Prices, random.Random], list[Reward]]


def _glory(_rolled: Rolled, value: float, prices: Prices, _rng: random.Random) -> list[Reward]:
    return [Reward("glory", max(1, math.floor(value * prices.glory)))]


def _shards(rolled: Rolled, value: float, prices: Prices, rng: random.Random) -> list[Reward]:
    """Shards of the civilizations you beat, dealt out one by one. Some land as Shards of the civilization's region."""
    total = math.floor(value * prices.shards)
    civs = rng.sample([e.civ for e in rolled.enemies], len(rolled.enemies))
    each, more = divmod(total, len(civs))
    dealt = ((civ, each + (place < more)) for place, civ in enumerate(civs))
    split = random.Random(f"{rolled.seed}:{rolled.number}:regions")  # leaves the chance of an item as it was
    found: Counter[tuple[str, str]] = Counter()
    for civ, amount in dealt:
        origin = origins().get(civ)  # made-up battles have civilizations of no region
        for _ in range(amount):
            regional = split.random() < prices.region_chance and origin is not None
            found[("region", origin.region) if regional and origin else ("shards", civ)] += 1
    return [Reward(kind, amount, of) for (kind, of), amount in found.items()]


def _crowns(_rolled: Rolled, value: float, prices: Prices, _rng: random.Random) -> list[Reward]:
    found = math.floor(value / prices.crown_every)
    return [Reward("crowns", found)] if found else []


def _item(rolled: Rolled, value: float, prices: Prices, rng: random.Random) -> list[Reward]:
    if rng.random() >= min(prices.item_most, value / prices.item_every):
        return []
    return [Reward("item", 1, item=Item(rng.randrange(1, 10**9), rolled.difficulty, rolled.potential))]


KINDS: tuple[Kind, ...] = (_glory, _shards, _crowns, _item)


def won(rolled: Rolled, prices: Prices) -> list[Reward]:
    """Pay a win. The same battle always pays the same."""
    rng = random.Random(f"{rolled.seed}:{rolled.number}:pay")
    value = worth(rolled, prices)
    return [reward for kind in KINDS for reward in kind(rolled, value, prices, rng)]


def _plain_duel(prices: Prices) -> int:
    """Return the Glory of winning a duel on Moderate without any modifier."""
    return math.floor(prices.levels["moderate"] * prices.enemy * prices.glory)


def lost(rolled: Rolled, prices: Prices, *, broken: Sequence[float], defeated: Sequence[bool] = ()) -> list[Reward]:
    """Pay a loss. `broken` says for each enemy how much of him you destroyed, by worth: 0 nothing, 1 all of him."""
    full = _glory(rolled, worth(rolled, prices), prices, random.Random(0))[0].amount
    enemies = len(rolled.enemies)
    parts = [min(1.0, max(0.0, part)) for part in broken[:enemies]]  # max first: what is no number counts as 0
    total = sum(parts)
    if total < prices.loss_from:
        return []
    share = prices.loss_share_duel if enemies == 1 else prices.loss_share
    amount = math.floor(full * share * (total / enemies) ** 2)
    fell = sum(out and part >= prices.fell_from for part, out in zip(parts, defeated, strict=False))
    if 2 * fell < enemies:
        half = (enemies + 1) // 2  # how many enemies are half of them
        amount = min(amount, math.floor((_plain_duel(prices) - 1) // 2 * min(1.0, total / half)))
    amount = min(max(1, amount), full - 1)
    return [Reward("glory", amount)] if amount > 0 else []
