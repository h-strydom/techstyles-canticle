"""Your civilization as it goes into a battle: your version of the one that was chosen on Your Civs."""

from dataclasses import dataclass

from crucible.civs.load import shipped
from crucible.civs.model import Effect, Piece
from crucible.give.later import units_of
from crucible.give.model import Command
from crucible.melee.fought import Swapped
from crucible.mixing.gifts import gifts, team_taken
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
    for_allies: tuple[Effect, ...] = ()  # what your allies get, and not you
    lost: str = ""  # the Lost Art
    team_taken: tuple[Command, ...] = ()  # those of `commands` that take your own team bonus from your allies

    @property
    def changed(self) -> int:
        """Count the slots that differ."""
        return len(self.swaps)


def yours(mixing: Mixing, stock: Stock | None) -> Yours:
    """Give what you play. Without a stock nothing was seen that could be given."""
    if stock is None:
        return Yours(main_civ(mixing))
    mix = mixing.of(main_civ(mixing))
    places = standing(stock, mixing, mix)
    swaps = tuple(Swapped(each.own.key, each.piece.key, each.version) for each in places if each.changed)
    taken = tuple(team_taken(stock, mixing, mix))
    return Yours(mix.civ, tuple(gifts(stock, mixing, mix)), swaps, lost=mix.lost, team_taken=taken)


def _own_unit(civ: str) -> Piece | None:
    return next((each for each in shipped().pieces.values() if each.civ == civ and each.slot == "unit"), None)


def castle_units(mine: Yours) -> tuple[str, ...]:
    """Give what stands in your unit slot where the mix fills it, both forms, or nothing where it is your own."""
    own = _own_unit(mine.civ)
    swap = next((each for each in mine.swaps if own and each.base == own.key), None)
    return units_of(shipped().pieces[swap.piece], swap.version) if swap else ()


def castle_unit(mine: Yours) -> str:
    """Name the unique unit that your Castle trains, the swapped one if it is, or nothing."""
    own = _own_unit(mine.civ)
    if own is None:
        return ""
    swapped = castle_units(mine)
    return swapped[0] if swapped else own.versions["normal"][0].on[0]
