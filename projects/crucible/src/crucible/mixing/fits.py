"""Why a piece would be of no use in a slot, whatever the player has."""

from crucible.civs.model import Piece
from crucible.give.buttons import clash
from crucible.give.take import effects_of
from crucible.mixing.places import Place
from crucible.mixing.stock import Stock
from crucible.mixing.use import useless


def refused(stock: Stock, places: tuple[Place, ...], slot: Place, piece: Piece, version: str) -> str:
    """Say why a piece of another civilization cannot stand in this slot of `places`, or nothing."""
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
    if said := useless(stock, civ, others, piece, version):
        return said
    # An own piece that stays is on the buttons of the game. Only what is brought shares the free one.
    brought = [e for each in others if each.piece.key != each.own.key for e in effects_of(each.piece, each.version)]
    return clash(stock.catalogue, [*brought, *effects_of(piece, version)])
