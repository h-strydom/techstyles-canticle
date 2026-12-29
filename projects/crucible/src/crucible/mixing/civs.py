"""The player's mixed civilizations: making them, and putting pieces into their slots."""

from dataclasses import replace

from crucible.battle import new_mark
from crucible.melee.save import Save
from crucible.mixing.model import Deal, Mix, Swap
from crucible.mixing.places import best, standing
from crucible.mixing.preview import preview
from crucible.mixing.prices import Prices
from crucible.mixing.shop import open_offer
from crucible.mixing.stock import Stock


def create(save: Save, stock: Stock, prices: Prices, civ: str) -> Save:
    """Start a mix from a civilization, and take it into use.

    Raises:
        ValueError: there is no such civilization.
    """
    if not stock.own(civ):
        raise ValueError(f"There are no {civ}.")
    mixing = save.mixing
    # Drawn once and kept, so that a restart deals the same cards.
    mixes, seed = (*mixing.mixes, Mix(civ)), mixing.seed or new_mark()
    mixing = replace(mixing, seed=seed, mixes=mixes, current=len(mixes) - 1)
    return open_offer(replace(save, mixing=mixing), stock, prices)


def choose(save: Save, number: int) -> Save:
    """Take another mix into use. The offer stays.

    Raises:
        ValueError: there is no mix of this number.
    """
    if not 0 <= number < len(save.mixing.mixes):
        raise ValueError("No mix of this number.")
    return replace(save, mixing=replace(save.mixing, current=number))


def forget(save: Save, number: int) -> Save:
    """Delete a mix. What was bought for it stays owned."""
    mixing = save.mixing
    if not 0 <= number < len(mixing.mixes):
        return save
    mixes = mixing.mixes[:number] + mixing.mixes[number + 1 :]
    current = mixing.current - (number < mixing.current)
    return replace(save, mixing=replace(mixing, mixes=mixes, current=max(min(current, len(mixes) - 1), 0)))


def put(save: Save, stock: Stock, prices: Prices, base: str, key: str) -> Save:
    """Put a piece that the player owns into the slot of `base` of the mix in use. `key` may be `base`: back it goes.

    Raises:
        ValueError: the swap cannot be made. The message says why.
    """
    mixing = save.mixing
    if not mixing.mixes:
        raise ValueError("No civilization was chosen.")
    mix = mixing.mixes[mixing.current]
    swaps = tuple(each for each in mix.swaps if each.base != base)
    if key != base:
        if key not in mixing.owned:
            raise ValueError(f"{key} is not yours.")
        if not (version := best(stock, mixing, stock.catalogue.piece(key))):
            raise ValueError("The game was not seen to give the version that is yours.")
        if refused := preview(stock, prices, mixing, base, Deal(key, version)).refused:
            raise ValueError(refused)
        swaps = (*swaps, Swap(base, key))
    elif all(each.own.key != base for each in standing(stock, prices, mixing, mix)):
        raise ValueError(f"The {mix.civ} have no slot of {base}.")
    mixes = tuple(replace(each, swaps=swaps) if n == mixing.current else each for n, each in enumerate(mixing.mixes))
    return replace(save, mixing=replace(mixing, mixes=mixes))
