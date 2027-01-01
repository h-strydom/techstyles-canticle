"""Holds the changes of Your Civs against what the upgrades open and against the room of the civilization."""

from crucible.complexity.allowed import refused
from crucible.complexity.cost import over, price, room, short, total
from crucible.complexity.levels import Levels
from crucible.complexity.stands import Stands
from crucible.mixing.have import Have
from crucible.mixing.model import Mixing
from crucible.mixing.places import Place, standing
from crucible.mixing.stock import Stock


def _stands(places: tuple[Place, ...]) -> list[Stands]:
    return [Stands(each.piece, None if each.added else each.own, each.version, each.age, each.twice) for each in places]


def _used(stock: Stock, levels: Levels, places: tuple[Place, ...]) -> int:
    return total(stock.prices, levels, _stands(places))


def takes(stock: Stock, have: Have, piece: Stands) -> int:
    """Give what one piece takes of the room."""
    return price(stock.prices, have.levels, piece)


def used(stock: Stock, have: Have, places: tuple[Place, ...]) -> int:
    """Give what a civilization's places take of the room."""
    return _used(stock, have.levels, places)


def room_of(stock: Stock, have: Have, civ: str) -> int:
    return room(stock.prices, have.levels, civ)


def not_open(have: Have, after: tuple[Place, ...], slot: str) -> str:
    """Say why the upgrades do not open what stands in the places of one kind, or nothing.

    Only that kind is asked, so that a kept civilization with too much of another can still be changed.
    """
    return refused(have.levels, [each for each in _stands(after) if each.piece.slot == slot])


def too_dear(stock: Stock, have: Have, before: tuple[Place, ...], after: tuple[Place, ...]) -> str:
    """Say why the room does not take the change from `before` to `after`, or nothing."""
    civ = before[0].own.civ
    levels = have.levels
    return short(_used(stock, levels, before), _used(stock, levels, after), room(stock.prices, levels, civ))


def overrun(stock: Stock, have: Have, mixing: Mixing) -> str:
    """Say what of the chosen civilization is more than the player has now, or nothing. It stays playable.

    An older save can have more swaps than the upgrades open, and a change of costs can put it over its room.
    """
    places = standing(stock, mixing, mixing.of(mixing.civ))
    if not places:
        return ""
    used = over(_used(stock, have.levels, places), room(stock.prices, have.levels, mixing.civ))
    return ". ".join(said.removesuffix(".") for said in (refused(have.levels, _stands(places)), used) if said)
