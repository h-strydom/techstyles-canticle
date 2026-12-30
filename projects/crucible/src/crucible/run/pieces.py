"""The pieces that the cards after a won battle of a run can hold: improvements of what stands, and new ones."""

import random
from dataclasses import dataclass

from crucible.civs.model import VERSIONS, Piece
from crucible.mixing.model import Mixing
from crucible.mixing.places import Place, standing
from crucible.mixing.stock import Stock
from crucible.mixing.use import useless

CARDS, IMPROVEMENTS = 3, 1  # at most so many cards, and so many of them improve what stands, when something can


@dataclass(frozen=True)
class Deal:
    """A card: a piece in the version that taking it gives."""

    piece: str
    version: str


def _next_version(stock: Stock, mixing: Mixing, piece: Piece, *, own: bool) -> str:
    """Give the version that the player can get next of a piece, or nothing. His civilization's own are his."""
    level = mixing.raised.get(piece.key, "normal" if own else "")
    higher = VERSIONS[VERSIONS.index(level) + 1 :] if level else VERSIONS[:1]
    return next((each for each in higher if (piece.key, each) in stock.offered), "")


def _improvements(stock: Stock, mixing: Mixing, places: tuple[Place, ...]) -> list[Deal]:
    found: list[Deal] = []
    for place in places:
        own = place.piece.civ == mixing.civ
        version = _next_version(stock, mixing, place.piece, own=own)
        others = tuple(each for each in places if each is not place)
        if version and not place.held and not useless(stock, mixing.civ, others, place.piece, version):
            found.append(Deal(place.piece.key, version))
    return found


def _fits(stock: Stock, civ: str, places: tuple[Place, ...], piece: Piece) -> bool:
    """Say whether there is a slot in which the piece would give something."""
    return any(
        not slot.held
        and slot.own.slot == piece.slot
        and not useless(stock, civ, tuple(each for each in places if each is not slot), piece, "normal")
        for slot in places
    )


def _new(stock: Stock, mixing: Mixing, places: tuple[Place, ...]) -> list[Deal]:
    standing_keys = {each.piece.key for each in places}
    found: list[Deal] = []
    for key, version in sorted(stock.offered):
        piece = stock.catalogue.piece(key)
        if version != "normal" or piece.civ == mixing.civ or key in mixing.raised or key in standing_keys:
            continue
        if _fits(stock, mixing.civ, places, piece):
            found.append(Deal(key, version))
    return found


def deal(stock: Stock, mixing: Mixing, seed: str) -> tuple[Deal, ...]:
    """Deal pieces for the chosen civilization. The same seed deals the same."""
    places = standing(stock, mixing, mixing.of(mixing.civ))
    rng = random.Random(seed)
    improvements = _improvements(stock, mixing, places)
    new = _new(stock, mixing, places)
    rng.shuffle(improvements)
    rng.shuffle(new)
    better = improvements[: max(IMPROVEMENTS, CARDS - len(new))]
    return tuple((better + new)[:CARDS])
