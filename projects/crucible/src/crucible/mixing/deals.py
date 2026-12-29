"""What an offer can hold, and dealing one. It follows from the seed and the number of the offer alone."""

import random

from crucible.civs.model import VERSIONS, Piece
from crucible.mixing.model import Deal, Mix, Mixing
from crucible.mixing.places import Place, standing
from crucible.mixing.prices import Prices
from crucible.mixing.stock import Stock
from crucible.mixing.use import useless


def next_version(stock: Stock, mixing: Mixing, piece: Piece, *, own: bool) -> str:
    """Give the version that the player can get next of a piece, or nothing. His civilization's own are his."""
    level = mixing.owned.get(piece.key, "normal" if own else "")
    higher = VERSIONS[VERSIONS.index(level) + 1 :] if level else VERSIONS[:1]
    return next((each for each in higher if (piece.key, each) in stock.offered), "")


def _improvements(stock: Stock, mixing: Mixing, civ: str, places: tuple[Place, ...]) -> list[Deal]:
    found: list[Deal] = []
    for place in places:
        version = next_version(stock, mixing, place.piece, own=place.piece.civ == civ)
        others = tuple(each for each in places if each is not place)
        if version and not place.held and not useless(stock, civ, others, place.piece, version):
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


def _new(stock: Stock, mixing: Mixing, civ: str, places: tuple[Place, ...]) -> list[Deal]:
    standing_keys = {each.piece.key for each in places}
    found: list[Deal] = []
    for key, version in sorted(stock.offered):
        piece = stock.catalogue.piece(key)
        if version != "normal" or piece.civ == civ or key in mixing.owned or key in standing_keys:
            continue
        if _fits(stock, civ, places, piece):
            found.append(Deal(key, version))
    return found


def deal(stock: Stock, prices: Prices, mixing: Mixing, mix: Mix, number: int) -> tuple[Deal, ...]:
    """Deal the offer of this number for a mix: improvements of what stands, and new pieces."""
    places = standing(stock, prices, mixing, mix)
    rng = random.Random(f"{mixing.seed}:{number}")
    improvements = _improvements(stock, mixing, mix.civ, places)
    new = _new(stock, mixing, mix.civ, places)
    rng.shuffle(improvements)
    rng.shuffle(new)
    better = improvements[: max(prices.improvements, prices.cards - len(new))]
    return tuple((better + new)[: prices.cards])
