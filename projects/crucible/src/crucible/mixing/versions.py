"""The versions that the player has of a piece, and the one that he chose to stand in a place."""

from dataclasses import replace

from crucible.civs.model import VERSIONS
from crucible.mixing.model import Mix, Mixing, Taken
from crucible.mixing.places import Place
from crucible.mixing.stock import Stock


def owned(stock: Stock, mixing: Mixing, slot: Place) -> tuple[str, ...]:
    """Give the versions that can stand in a place: Normal, and what was raised and can be given."""
    if slot.held:
        return VERSIONS[:1]
    raised = VERSIONS.index(mixing.raised.get(slot.piece.key, "normal"))
    higher = VERSIONS[1 : raised + 1]
    return (*VERSIONS[:1], *(each for each in higher if (slot.piece.key, each) in stock.offered))


def taking(mix: Mix, base: str, version: str) -> Mix:
    """Give the version of a civilization with this version chosen for the place of `base`."""
    others = tuple(each for each in mix.versions if each.base != base)
    if version == VERSIONS[0]:
        return replace(mix, versions=others)
    before = next((each for each in mix.versions if each.base == base), Taken(base, version))
    return replace(mix, versions=(*others, replace(before, version=version)))  # keeps what a later build wrote
