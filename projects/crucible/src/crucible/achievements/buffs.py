"""What the achievements of a save give, all together."""

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from crucible.achievements.book import Achievement
from crucible.achievements.held import held
from crucible.civs.model import Effect
from crucible.feats.book import BOOK
from crucible.melee.save import Save


@dataclass(frozen=True)
class Bonus:
    """What acts in a battle, `upgrades` and `effects`, and what acts in the menus."""

    upgrades: Mapping[str, int] = field(default_factory=dict[str, int])
    effects: tuple[Effect, ...] = ()
    boons: int = 0
    crowns: int = 0
    swaps: int = 0


def given(one: Achievement, proven: Callable[[str], bool]) -> bool:
    """Say whether a battle gets what it gives: a match has shown it, or the upgrade that it goes into.

    Nothing is given in a battle that no match has shown. `proven` says whether an upgrade of the store was.
    """
    return bool(one.seen) or (bool(one.buff.upgrades) and all(map(proven, one.buff.upgrades)))


def bonus(
    save: Save,
    proven: Callable[[str], bool],
    seen: frozenset[str] = BOOK.seen,
    every: Sequence[Achievement] | None = None,
) -> Bonus:
    """Add up what the save has earned."""
    mine = held(save, seen, every)
    upgrades: Counter[str] = Counter()
    effects: list[Effect] = []
    for one in mine:
        if given(one, proven):
            upgrades.update(one.buff.upgrades)
            effects += one.buff.effects
    return Bonus(
        dict(upgrades),
        tuple(effects),
        sum(one.buff.boons for one in mine),
        sum(one.buff.crowns for one in mine),
        sum(one.buff.swaps for one in mine),
    )
