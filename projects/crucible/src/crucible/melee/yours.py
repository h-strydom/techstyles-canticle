"""Your civilization as it goes into a battle: your version of the one that was chosen on Your Civs."""

from dataclasses import dataclass

from crucible.give.model import Command
from crucible.mixing.gifts import gifts
from crucible.mixing.have import main_civ
from crucible.mixing.model import FIRST, Mixing
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock


@dataclass(frozen=True)
class Yours:
    """`commands` are what the script does for your version, and `changed` counts its slots that differ.

    `builds` are buildings of yours and `wild` what belongs to nobody, put on the map near your Town Center.
    """

    civ: str = FIRST
    commands: tuple[Command, ...] = ()
    changed: int = 0
    builds: tuple[str, ...] = ()
    wild: tuple[str, ...] = ()


def yours(mixing: Mixing, stock: Stock | None, finest: str = "perfect") -> Yours:
    """Give what you play. Without a stock nothing was seen that could be given. `finest` limits borrowed pieces."""
    if stock is None:
        return Yours(main_civ(mixing))
    mix = mixing.of(main_civ(mixing))
    changed = sum(place.changed for place in standing(stock, mixing, mix, finest))
    return Yours(mix.civ, tuple(gifts(stock, mixing, mix, finest)), changed)
