"""What stands in each slot of a civilization, and beside them."""

from collections.abc import Mapping
from dataclasses import dataclass

from crucible.civs.model import VERSIONS, Piece
from crucible.mixing.double import can_double
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.stock import Stock

ADDABLE = ("unit", "team")  # the kinds of which one more can stand beside the own one


@dataclass(frozen=True)
class Place:
    """One slot. `held` says why nothing else can stand in it. `age` is that of a unique technology, or nothing.

    An `added` one stands beside the own ones, and its `own` is its piece. A `twice` one counts twice.
    """

    own: Piece
    piece: Piece
    version: str = "normal"
    held: str = ""
    age: str = ""
    added: bool = False
    twice: bool = False

    @property
    def replaced(self) -> bool:
        """Whether the own piece has to be taken away before this one is given."""
        return not self.added and (
            self.piece.key != self.own.key or self.version != "normal" or self.age != self.piece.age
        )

    @property
    def changed(self) -> bool:
        """Whether the game has to be told anything: the own piece in Normal is what it does by itself."""
        return self.added or self.twice or self.replaced


def best(stock: Stock, mixing: Mixing, piece: Piece, wanted: str = VERSIONS[-1]) -> str:
    """Give the highest version up to `wanted` that the player raised it to and that can be given, or nothing."""
    level = min(VERSIONS.index(mixing.raised.get(piece.key, "normal")), VERSIONS.index(wanted))
    found = [each for each in VERSIONS[: level + 1] if (piece.key, each) in stock.offered]
    return found[-1] if found else ""


def _held(stock: Stock, own: Piece) -> str:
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
    for swap in reversed(mix.swaps):
        piece, slot = stock.catalogue.pieces.get(swap.piece), own.get(swap.base)
        if not piece or not slot or held[swap.base] or swap.base in found or swap.piece in taken:
            continue
        fits = piece.civ != mix.civ and piece.slot == slot.slot
        if fits and (version := best(stock, mixing, piece, chosen.get(swap.base, VERSIONS[0]))):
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
        twice = mix.twice == own.key and own.slot == "bonus" and can_double(piece.versions[version])
        found.append(Place(own, piece, version, held[own.key], age, twice=twice))
    return (*found, *_added(stock, mixing, mix, {each.piece.key for each in found}))


def _added(stock: Stock, mixing: Mixing, mix: Mix, taken: set[str]) -> list[Place]:
    """Give the pieces that stand beside the own ones, one of each kind at most. The save is not trusted here."""
    chosen = {each.base: each.version for each in mix.versions}
    found: dict[str, Place] = {}
    for key in reversed(mix.added):
        piece = stock.catalogue.pieces.get(key)
        if not piece or piece.civ == mix.civ or piece.slot not in ADDABLE or piece.slot in found or key in taken:
            continue
        if version := best(stock, mixing, piece, chosen.get(key, VERSIONS[0])):
            found[piece.slot] = Place(piece, piece, version, added=True)
    return [found[slot] for slot in ADDABLE if slot in found]


def in_order(places: tuple[Place, ...], mix: Mix) -> tuple[Place, ...]:
    """Give the slots with the one that was filled last at the end."""
    order = {each.base: number for number, each in enumerate(mix.swaps, start=1)}
    return tuple(sorted(places, key=lambda place: order.get(place.own.key, 0)))
