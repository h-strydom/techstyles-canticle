"""What the achievements of a save give, all together."""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from crucible.achievements.book import Achievement
from crucible.achievements.held import held
from crucible.civs.model import Effect
from crucible.melee.save import Save


@dataclass(frozen=True)
class Bonus:
    """What acts in a battle, `upgrades` and `effects`, and what acts in the menus."""

    upgrades: Mapping[str, int] = field(default_factory=dict[str, int])
    effects: tuple[Effect, ...] = ()
    boons: int = 0
    crowns: int = 0
    swaps: int = 0


def bonus(save: Save, every: Sequence[Achievement] | None = None) -> Bonus:
    """Add up what the achievements give that the player has accepted."""
    mine = held(save, every)
    upgrades: Counter[str] = Counter()
    effects: list[Effect] = []
    for one in mine:
        upgrades.update(one.buff.upgrades)
        effects += one.buff.effects
    return Bonus(
        dict(upgrades),
        tuple(effects),
        sum(one.buff.boons for one in mine),
        sum(one.buff.crowns for one in mine),
        sum(one.buff.swaps for one in mine),
    )
