"""Your civilization as it goes into a battle: the mix that is in use, or the one that everybody starts with."""

from dataclasses import dataclass

from crucible.give.commands import Command
from crucible.mixing import prices
from crucible.mixing.gifts import gifts
from crucible.mixing.model import Mixing
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock

FIRST = "Britons"  # what you play as long as you have mixed nothing


@dataclass(frozen=True)
class Yours:
    """`commands` are what the script does for your mix, and `changed` counts its slots that differ."""

    civ: str = FIRST
    commands: tuple[Command, ...] = ()
    changed: int = 0


def yours(mixing: Mixing, stock: Stock | None) -> Yours:
    """Give what you play. Without a stock nothing was seen that could be given."""
    if stock is None or not mixing.mixes:
        return Yours()
    mix, costs = mixing.mixes[mixing.current], prices.load()
    changed = sum(place.changed for place in standing(stock, costs, mixing, mix))
    return Yours(mix.civ, tuple(gifts(stock, costs, mixing, mix)), changed)
