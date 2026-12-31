"""What stands in each slot of a civilization."""

from collections.abc import Mapping
from dataclasses import dataclass

from crucible.civs.model import VERSIONS, Effect, Piece
from crucible.give.buttons import clash
from crucible.give.take import effects_of
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.stock import Stock

FIXED = ("team",)  # a team bonus stays with its civilization


@dataclass(frozen=True)
class Place:
    """One slot. `held` says why nothing else can stand in it. `age` is that of a unique technology, or nothing."""

    own: Piece
    piece: Piece
    version: str = "normal"
    held: str = ""
    age: str = ""

    @property
    def changed(self) -> bool:
        """Whether the game has to be told anything: the own piece in Normal is what it does by itself."""
        return self.piece.key != self.own.key or self.version != "normal" or self.age != self.piece.age


def best(stock: Stock, mixing: Mixing, piece: Piece, finest: str = VERSIONS[-1]) -> str:
    """Give the highest version that the player raised it to and that can be given, or nothing."""
    level = min(VERSIONS.index(mixing.raised.get(piece.key, "normal")), VERSIONS.index(finest))
    found = [each for each in VERSIONS[: level + 1] if (piece.key, each) in stock.offered]
    return found[-1] if found else ""


def _held(stock: Stock, own: Piece) -> str:
    if own.slot in FIXED:
        return "a team bonus stays with its civilization"
    if own.key not in stock.removable:
        return "it cannot be taken away in the game yet"
    return ""


def _swapped(
    stock: Stock, mixing: Mixing, mix: Mix, held: Mapping[str, str], finest: str
) -> dict[str, tuple[Piece, str]]:
    """Give the pieces of others that stand, by the key of the own piece whose slot each has.

    The save is not trusted here: a proof can go away and come back, and a swap that did nothing meanwhile must not
    put a piece in twice. Of two swaps the later one counts.
    """
    own = {each.key: each for each in stock.own(mix.civ)}
    found: dict[str, tuple[Piece, str]] = {}
    taken: set[str] = set()
    brought: list[Effect] = []
    for swap in reversed(mix.swaps):
        piece, slot = stock.catalogue.pieces.get(swap.piece), own.get(swap.base)
        if not piece or not slot or held[swap.base] or swap.base in found or swap.piece in taken:
            continue
        fits = piece.civ != mix.civ and piece.slot == slot.slot
        if fits and (version := best(stock, mixing, piece, finest)):
            if clash(stock.catalogue, [*brought, *effects_of(piece, version)]):
                continue  # on one button with a swap that was made later
            brought += effects_of(piece, version)
            found[swap.base] = piece, version
            taken.add(piece.key)
    return found


def standing(stock: Stock, mixing: Mixing, mix: Mix, finest: str = VERSIONS[-1]) -> tuple[Place, ...]:
    """Give the slots of a civilization, in the order of its own pieces. `finest` limits borrowed pieces."""
    held = {own.key: _held(stock, own) for own in stock.own(mix.civ)}
    swapped = _swapped(stock, mixing, mix, held, finest)
    moved = {each.base: each.age for each in mix.moved}
    found: list[Place] = []
    for own in stock.own(mix.civ):
        if own.key in swapped:
            piece, version = swapped[own.key]
        else:
            piece, version = own, "normal" if held[own.key] else best(stock, mixing, own) or "normal"
        age = piece.age and (piece.age if held[own.key] else moved.get(own.key, piece.age))
        found.append(Place(own, piece, version, held[own.key], age))
    return tuple(found)


def in_order(places: tuple[Place, ...], mix: Mix) -> tuple[Place, ...]:
    """Give the slots with the one that was filled last at the end."""
    order = {each.base: number for number, each in enumerate(mix.swaps, start=1)}
    return tuple(sorted(places, key=lambda place: order.get(place.own.key, 0)))
