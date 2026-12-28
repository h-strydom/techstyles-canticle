"""What a battle pays, as a list of rewards. A new kind of reward is one more function in `KINDS`.

A win pays by the worth of the battle. A loss pays only for enemies that really fell by your doing, and less than
the win. Giving up must never be the fastest way to earn: the first enemies pay less than their share of the whole,
and as long as fewer than half fell it stays under half of what winning a plain duel pays.
"""

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

from crucible.melee.model import Item, Rolled
from crucible.melee.prices import Prices
from crucible.melee.worth import worth


@dataclass(frozen=True)
class Reward:
    """So much of one thing. Shards are of one civilization."""

    kind: str
    amount: int
    civ: str = ""
    item: Item | None = None


Kind = Callable[[Rolled, float, Prices, random.Random], list[Reward]]


def _glory(_rolled: Rolled, value: float, prices: Prices, _rng: random.Random) -> list[Reward]:
    return [Reward("glory", max(1, math.floor(value * prices.glory)))]


def _shards(rolled: Rolled, value: float, prices: Prices, rng: random.Random) -> list[Reward]:
    """Shards of the civilizations you beat, dealt out one by one."""
    total = math.floor(value * prices.shards)
    civs = rng.sample([e.civ for e in rolled.enemies], len(rolled.enemies))
    each, more = divmod(total, len(civs))
    dealt = ((civ, each + (place < more)) for place, civ in enumerate(civs))
    return [Reward("shards", amount, civ) for civ, amount in dealt if amount]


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


def lost(rolled: Rolled, prices: Prices, *, down: int) -> list[Reward]:
    """Pay a loss. `down` is how many enemies really fell by your doing."""
    full = _glory(rolled, worth(rolled, prices), prices, random.Random(0))[0].amount
    enemies = len(rolled.enemies)
    down = max(0, min(down, enemies - 1))  # on a loss, one enemy at least still stands
    amount = math.floor(full * prices.loss_share * (down / enemies) ** 2)
    if 2 * down < enemies:
        first = (enemies + 1) // 2  # how many enemies are half of them
        amount = min(amount, (_plain_duel(prices) - 1) // 2 * down // first)
    return [Reward("glory", amount)] if amount > 0 else []
