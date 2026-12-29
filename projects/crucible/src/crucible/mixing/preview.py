"""What a swap would do, said before it is made and in the words of the cards."""

from dataclasses import dataclass

from crucible.civs.model import Piece
from crucible.civs.words import Words
from crucible.mixing.model import Deal, Mixing
from crucible.mixing.places import Place, standing
from crucible.mixing.prices import Prices
from crucible.mixing.stock import Stock
from crucible.mixing.together import notes
from crucible.mixing.use import useless


@dataclass(frozen=True)
class Preview:
    """What is lost and what is won. A swap with `refused` cannot be made."""

    lost: str
    won: str
    notes: tuple[str, ...] = ()
    refused: str = ""


def _left_idle(stock: Stock, civ: str, before: tuple[Place, ...], after: tuple[Place, ...]) -> tuple[str, ...]:
    """Name the pieces that stay and that give nothing once the swap is made."""
    found: list[str] = []
    for old, new in zip(before, after, strict=True):
        if old != new or new.held:
            continue
        rest = [tuple(p for p in places if p.own.key != new.own.key) for places in (before, after)]
        was, now = (useless(stock, civ, each, new.piece, new.version) for each in rest)
        if now and not was:
            found.append(f"{new.piece.key} then gives nothing: {now}.")
    return tuple(found)


def _why_not(stock: Stock, places: tuple[Place, ...], slot: Place, piece: Piece, version: str) -> str:
    civ = slot.own.civ
    others = tuple(each for each in places if each.own.key != slot.own.key)
    if slot.held:
        return slot.held
    if piece.slot != slot.own.slot:
        return "it is of another kind than the slot"
    if piece.civ == civ:
        return "a piece of the civilization itself stands only in its own slot"
    if any(each.piece.key == piece.key for each in others):
        return "it stands in this civilization already"
    return useless(stock, civ, others, piece, version)


def preview(stock: Stock, prices: Prices, mixing: Mixing, base: str, card: Deal) -> Preview:
    """Say what putting a piece into the slot of `base` of the mix in use would do. The own piece can always go back.

    Raises:
        ValueError: no civilization was chosen, or it has no such slot.
    """
    if not mixing.mixes:
        raise ValueError("No civilization was chosen.")
    mix = mixing.mixes[mixing.current]
    places = standing(stock, prices, mixing, mix)
    slot = next((each for each in places if each.own.key == base), None)
    if slot is None:
        raise ValueError(f"The {mix.civ} have no slot of {base}.")
    piece, words = stock.catalogue.piece(card.piece), Words(stock.catalogue)
    new = Place(slot.own, piece, card.version)
    after = tuple(new if each is slot else each for each in places)
    others = tuple(each for each in places if each is not slot)
    return Preview(
        lost=words.card(slot.piece, slot.version),
        won=words.card(piece, card.version),
        notes=(*notes(stock, others, new), *_left_idle(stock, mix.civ, places, after)),
        refused="" if piece.key == base else _why_not(stock, places, slot, piece, card.version),
    )
