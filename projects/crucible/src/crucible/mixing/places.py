"""What stands in each slot of a mixed civilization."""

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


def _place(stock: Stock, mixing: Mixing, own: Piece, swapped: str, held: str) -> Place:
    if held:
        return Place(own, own, held=held)
    piece = stock.catalogue.pieces.get(swapped)
    # A proof can go away with a new version of the game. The own piece then stands again, and nothing is forgotten.
    if piece and piece.key in mixing.owned and (version := best(stock, mixing, piece)):
        return Place(own, piece, version)
    return Place(own, own, best(stock, mixing, own) or "normal")


def standing(stock: Stock, prices: Prices, mixing: Mixing, mix: Mix) -> tuple[Place, ...]:
    """Give the slots of a mix, in the order of the civilization's own pieces."""
    swapped = {each.base: each.piece for each in mix.swaps}
    return tuple(
        _place(stock, mixing, own, swapped.get(own.key, ""), _held(stock, prices, own)) for own in stock.own(mix.civ)
    )


def in_order(places: tuple[Place, ...], mix: Mix) -> tuple[Place, ...]:
    """Give the slots with the one that was filled last at the end."""
    order = {each.base: number for number, each in enumerate(mix.swaps, start=1)}
    return tuple(sorted(places, key=lambda place: order.get(place.own.key, 0)))
