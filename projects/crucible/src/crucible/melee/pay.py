"""What a battle pays, as a list of rewards. A new kind of reward is one more function in `KINDS`.

A win pays by the worth of the battle. A loss pays for each enemy brought down and a little for having fought, and
less than the win. A battle that was given up before a fight pays nothing, or giving up would be the fastest way to
earn.
"""

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

from crucible.melee.model import Rolled
from crucible.melee.prices import Prices
from crucible.melee.worth import worth


@dataclass(frozen=True)
class Reward:
    """So much of one thing. Shards are of one civilization."""

    kind: str
    amount: int
    civ: str = ""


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


def _item(_rolled: Rolled, value: float, prices: Prices, rng: random.Random) -> list[Reward]:
    return [Reward("item", 1)] if rng.random() < min(prices.item_most, value / prices.item_every) else []


KINDS: tuple[Kind, ...] = (_glory, _shards, _crowns, _item)


def won(rolled: Rolled, prices: Prices) -> list[Reward]:
    """Pay a win. The same battle always pays the same."""
    rng = random.Random(f"{rolled.seed}:{rolled.number}:pay")
    value = worth(rolled, prices)
    return [reward for kind in KINDS for reward in kind(rolled, value, prices, rng)]


def lost(rolled: Rolled, prices: Prices, *, down: int, fought: bool) -> list[Reward]:
    """Pay a loss. `down` is how many enemies fell, `fought` whether you did anything to them at all."""
    full = _glory(rolled, worth(rolled, prices), prices, random.Random(0))[0].amount
    share = min(down, len(rolled.enemies) - 1) / len(rolled.enemies)  # on a loss, one enemy at least still stands
    amount = math.floor(full * prices.loss_share * share) + (prices.loss_for_fighting if fought or down else 0)
    amount = min(amount, full - 1)
    return [Reward("glory", amount)] if amount > 0 else []
