"""Your civilization as it goes into a battle: your version of the one that was chosen on Your Civs."""

from dataclasses import dataclass

from crucible.civs.load import shipped
from crucible.civs.model import Effect
from crucible.give.model import Command
from crucible.melee.fought import Swapped
from crucible.mixing.gifts import gifts
from crucible.mixing.have import main_civ
from crucible.mixing.model import FIRST, Mixing
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock


@dataclass(frozen=True)
class Yours:
    """`commands` are what the script does for your version, and `swaps` its slots that differ.

    `builds` are buildings of yours and `wild` what belongs to nobody, put on the map near your Town Center.
    """

    civ: str = FIRST
    commands: tuple[Command, ...] = ()
    swaps: tuple[Swapped, ...] = ()
    builds: tuple[str, ...] = ()
    wild: tuple[str, ...] = ()
    effects: tuple[Effect, ...] = ()  # of the items that are worn

    @property
    def changed(self) -> int:
        """Count the slots that differ."""
        return len(self.swaps)


def yours(mixing: Mixing, stock: Stock | None, finest: str = "perfect") -> Yours:
    """Give what you play. Without a stock nothing was seen that could be given. `finest` limits borrowed pieces."""
    if stock is None:
        return Yours(main_civ(mixing))
    mix = mixing.of(main_civ(mixing))
    places = standing(stock, mixing, mix, finest)
    swaps = tuple(Swapped(each.own.key, each.piece.key, each.version) for each in places if each.changed)
    return Yours(mix.civ, tuple(gifts(stock, mixing, mix, finest)), swaps)


def castle_unit(mine: Yours) -> str:
    """Name the unique unit that your Castle trains, the swapped one if it is, or nothing."""
    pieces = shipped().pieces
    own = next((each for each in pieces.values() if each.civ == mine.civ and each.slot == "unit"), None)
    if own is None:
        return ""
    key = next((each.piece for each in mine.swaps if each.base == own.key), own.key)
    return pieces[key].versions["normal"][0].on[0]
