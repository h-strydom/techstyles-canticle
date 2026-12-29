"""Getting pieces: with a swap that a win earned, or with Glory. Each takes a save and gives the new one."""

import math
from collections.abc import Mapping
from dataclasses import dataclass, replace

from crucible.melee.save import Save
from crucible.mixing.deals import deal, next_version
from crucible.mixing.model import Deal
from crucible.mixing.prices import Prices
from crucible.mixing.stock import Stock

GLORY = "glory"
_TRIES = 20


@dataclass(frozen=True)
class Cost:
    """What a card costs without a swap."""

    glory: int
    shards: int


def swaps_left(save: Save, prices: Prices) -> int:
    """Count the swaps that wait. They follow from the won battles, so a result can never earn them twice."""
    return max(save.won * prices.swaps_for_a_win - save.mixing.swaps_used, 0)


def cost(save: Save, stock: Stock, prices: Prices, card: Deal) -> Cost:
    """Give the price of a card. Shards of the piece's civilization are used first."""
    full = prices.glory[card.version]
    held = save.purse.get(f"shards:{stock.catalogue.piece(card.piece).civ}", 0)
    shards = min(held, math.ceil(full / prices.glory_for_a_shard))
    return Cost(max(full - shards * prices.glory_for_a_shard, 0), shards)


@dataclass(frozen=True)
class Pick:
    """A card of the offer of one number, and how it is paid."""

    number: int
    place: int
    with_swap: bool


def _still(save: Save, stock: Stock, card: Deal) -> bool:
    """Say whether taking the card would still give what it shows."""
    piece, mixing = stock.catalogue.pieces.get(card.piece), save.mixing
    if piece is None:
        return False
    # A higher version of an own piece stands only once the game's own can be taken away.
    in_use = mixing.mixes[mixing.current].civ if mixing.mixes else ""
    if card.version != "normal" and piece.civ == in_use and piece.key not in stock.removable:
        return False
    # Normal is a card only for another civilization's piece. A higher one can be of a piece that was never bought.
    own = card.version != "normal" and card.piece not in save.mixing.owned
    return next_version(stock, save.mixing, piece, own=own) == card.version


def open_offer(save: Save, stock: Stock, prices: Prices) -> Save:
    """Deal an offer if none is open. An open one stays as it is, but for cards that can no longer be given."""
    mixing = save.mixing
    if kept := tuple(card for card in mixing.offer if _still(save, stock, card)):
        return replace(save, mixing=replace(mixing, offer=kept))
    if not mixing.mixes:
        return save
    found = deal(stock, prices, mixing, mixing.mixes[mixing.current], mixing.number + 1)
    number = mixing.number + 1 if found else mixing.number
    return replace(save, mixing=replace(mixing, offer=found, number=number))


def _spent(purse: Mapping[str, int], wanted: Mapping[str, int]) -> dict[str, int]:
    found = dict(purse)
    for name, amount in wanted.items():
        if found.get(name, 0) < amount:
            raise ValueError(f"Not enough {name.partition(':')[0].capitalize()}.")
        if amount:
            found[name] -= amount
    return found


def take(save: Save, stock: Stock, prices: Prices, pick: Pick) -> Save:
    """Take a card of the offer, and deal the next one. A pick from another offer changes nothing.

    Raises:
        ValueError: there is no swap, or not enough Glory.
    """
    mixing = save.mixing
    if pick.number != mixing.number or not 0 <= pick.place < len(mixing.offer):
        return save
    card = mixing.offer[pick.place]
    if not _still(save, stock, card):
        return save
    purse, used = save.purse, mixing.swaps_used
    if pick.with_swap:
        if not swaps_left(save, prices):
            raise ValueError("No swap waits. A won battle earns one.")
        used += 1
    else:
        price = cost(save, stock, prices, card)
        civ = stock.catalogue.piece(card.piece).civ
        purse = _spent(purse, {GLORY: price.glory, f"shards:{civ}": price.shards})
    mixing = replace(mixing, owned={**mixing.owned, card.piece: card.version}, offer=(), swaps_used=used)
    return open_offer(replace(save, purse=purse, mixing=mixing), stock, prices)


def reroll(save: Save, stock: Stock, prices: Prices, number: int) -> Save:
    """Pay Glory for another offer. It costs nothing when there are no other cards to show.

    Raises:
        ValueError: not enough Glory.
    """
    mixing = save.mixing
    if number != mixing.number or not mixing.offer or not mixing.mixes:
        return save
    mix, shown = mixing.mixes[mixing.current], set(mixing.offer)
    # By chance a number can deal the same cards again, so the next ones are tried before it gives up.
    for anew in range(number + 1, number + 1 + _TRIES):
        found = deal(stock, prices, mixing, mix, anew)
        if not set(found) <= shown:
            purse = _spent(save.purse, {GLORY: prices.reroll})
            return replace(save, purse=purse, mixing=replace(mixing, offer=found, number=anew))
    return save
