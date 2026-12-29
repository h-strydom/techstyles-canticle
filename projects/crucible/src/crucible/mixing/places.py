"""What stands in each slot of a mixed civilization."""

from collections.abc import Mapping
from dataclasses import dataclass

from crucible.civs.model import VERSIONS, Piece
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.prices import Prices
from crucible.mixing.stock import Stock


@dataclass(frozen=True)
class Place:
    """One slot. `held` says why nothing else can stand in it."""

    own: Piece
    piece: Piece
    version: str = "normal"
    held: str = ""

    @property
    def changed(self) -> bool:
        """Whether the game has to be told anything: the own piece in Normal is what it does by itself."""
        return self.piece.key != self.own.key or self.version != "normal"


def best(stock: Stock, mixing: Mixing, piece: Piece) -> str:
    """Give the highest version that the player owns and that can still be given, or nothing."""
    owned = VERSIONS.index(mixing.owned.get(piece.key, "normal"))
    found = [each for each in VERSIONS[: owned + 1] if (piece.key, each) in stock.offered]
    return found[-1] if found else ""


def _held(stock: Stock, prices: Prices, own: Piece) -> str:
    if own.slot in prices.fixed_slots:
        return "a team bonus stays with its civilization"
    if own.key not in stock.removable:
        return "it cannot be taken away in the game yet"
    return ""


def _swapped(stock: Stock, mixing: Mixing, mix: Mix, held: Mapping[str, str]) -> dict[str, tuple[Piece, str]]:
    """Give the pieces of others that stand, by the key of the own piece whose slot each has.

    The save is not trusted here: a proof can go away and come back, and a swap that did nothing meanwhile must not
    put a piece in twice. Of two swaps the later one counts.
    """
    own = {each.key: each for each in stock.own(mix.civ)}
    found: dict[str, tuple[Piece, str]] = {}
    taken: set[str] = set()
    for swap in reversed(mix.swaps):
        piece, slot = stock.catalogue.pieces.get(swap.piece), own.get(swap.base)
        if not piece or not slot or held[swap.base] or swap.base in found or swap.piece in taken:
            continue
        fits = piece.civ != mix.civ and piece.slot == slot.slot and piece.key in mixing.owned
        if fits and (version := best(stock, mixing, piece)):
            found[swap.base] = piece, version
            taken.add(piece.key)
    return found


def standing(stock: Stock, prices: Prices, mixing: Mixing, mix: Mix) -> tuple[Place, ...]:
    """Give the slots of a mix, in the order of the civilization's own pieces."""
    held = {own.key: _held(stock, prices, own) for own in stock.own(mix.civ)}
    swapped = _swapped(stock, mixing, mix, held)
    found: list[Place] = []
    for own in stock.own(mix.civ):
        if own.key in swapped:
            found.append(Place(own, *swapped[own.key]))
        else:
            version = "normal" if held[own.key] else best(stock, mixing, own) or "normal"
            found.append(Place(own, own, version, held[own.key]))
    return tuple(found)


def in_order(places: tuple[Place, ...], mix: Mix) -> tuple[Place, ...]:
    """Give the slots with the one that was filled last at the end."""
    order = {each.base: number for number, each in enumerate(mix.swaps, start=1)}
    return tuple(sorted(places, key=lambda place: order.get(place.own.key, 0)))
