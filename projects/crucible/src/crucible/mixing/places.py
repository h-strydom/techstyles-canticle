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


def best(stock: Stock, mixing: Mixing, piece: Piece, wanted: str = VERSIONS[-1]) -> str:
    """Give the highest version up to `wanted` that the player raised it to and that can be given, or nothing."""
    level = min(VERSIONS.index(mixing.raised.get(piece.key, "normal")), VERSIONS.index(wanted))
    found = [each for each in VERSIONS[: level + 1] if (piece.key, each) in stock.offered]
    return found[-1] if found else ""


def _held(stock: Stock, own: Piece) -> str:
    if own.slot in FIXED:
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
    chosen = {each.base: each.version for each in mix.versions}
    found: dict[str, tuple[Piece, str]] = {}
    taken: set[str] = set()
    brought: list[Effect] = []
    for swap in reversed(mix.swaps):
        piece, slot = stock.catalogue.pieces.get(swap.piece), own.get(swap.base)
        if not piece or not slot or held[swap.base] or swap.base in found or swap.piece in taken:
            continue
        fits = piece.civ != mix.civ and piece.slot == slot.slot
        if fits and (version := best(stock, mixing, piece, chosen.get(swap.base, VERSIONS[0]))):
            if clash(stock.catalogue, [*brought, *effects_of(piece, version)]):
                continue  # on one button with a swap that was made later
            brought += effects_of(piece, version)
            found[swap.base] = piece, version
            taken.add(piece.key)
    return found


def standing(stock: Stock, mixing: Mixing, mix: Mix) -> tuple[Place, ...]:
    """Give the slots of a civilization, in the order of its own pieces."""
    held = {own.key: _held(stock, own) for own in stock.own(mix.civ)}
    swapped = _swapped(stock, mixing, mix, held)
    moved = {each.base: each.age for each in mix.moved}
    chosen = {each.base: each.version for each in mix.versions}
    found: list[Place] = []
    for own in stock.own(mix.civ):
        if own.key in swapped:
            piece, version = swapped[own.key]
        else:
            wanted = VERSIONS[0] if held[own.key] else chosen.get(own.key, VERSIONS[0])
            piece, version = own, best(stock, mixing, own, wanted) or VERSIONS[0]
        age = piece.age and (piece.age if held[own.key] else moved.get(own.key, piece.age))
        found.append(Place(own, piece, version, held[own.key], age))
    return tuple(found)


def in_order(places: tuple[Place, ...], mix: Mix) -> tuple[Place, ...]:
    """Give the slots with the one that was filled last at the end."""
    order = {each.base: number for number, each in enumerate(mix.swaps, start=1)}
    return tuple(sorted(places, key=lambda place: order.get(place.own.key, 0)))
