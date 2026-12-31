"""What a battle gives the player for his civilization, for `give.scenario.add` as the test bench uses it."""

from dataclasses import replace

from crucible.civs.model import Effect
from crucible.give.commands import commands
from crucible.give.model import Change, Command
from crucible.give.take import effects_of, removal
from crucible.mixing import lost
from crucible.mixing.double import Prices, again
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.places import Place, in_order, standing
from crucible.mixing.stock import Stock


def _given(place: Place, prices: Prices) -> tuple[Effect, ...]:
    """Give what the script gives of one place, a second time over where it counts twice."""
    effects = effects_of(replace(place.piece, age=place.age), place.version)
    once = effects if place.replaced or place.added else ()  # the own one in Normal is there already
    return once + (again(effects, prices) if place.twice else ())


def _commands(stock: Stock, place: Place) -> list[Command]:
    found = [c for effect in _given(place, stock.catalogue.prices) for c in commands(stock.catalogue, effect)]
    if place.piece.slot != "team":
        return found
    # A team bonus is the allies' too, as the game does it with a civilization's own.
    return [replace(c, shared=True) if isinstance(c, Change) else c for c in found]


def _removal(stock: Stock, place: Place) -> list[Command]:
    found = [c for effect in removal(place.own) for c in commands(stock.catalogue, effect)]
    if place.own.slot != "team":
        return found
    return [replace(c, shared=True) if isinstance(c, Change) else c for c in found]


def team_taken(stock: Stock, mixing: Mixing, mix: Mix) -> list[Command]:
    """Give what `gifts` takes from the allies too: the own team bonus, where another stands in its place."""
    places = in_order(standing(stock, mixing, mix), mix)
    return [c for place in places if place.replaced and place.own.slot == "team" for c in _removal(stock, place)]


def gifts(stock: Stock, mixing: Mixing, mix: Mix) -> list[Command]:
    """Give first what takes the swapped own pieces away, then what stands in their place, and the Lost Art."""
    places = in_order(standing(stock, mixing, mix), mix)
    found = [c for place in places if place.replaced for c in _removal(stock, place)]
    for place in places:
        if place.changed:
            found += _commands(stock, place)
    return [*found, *lost.commands_of(stock.catalogue, mix)]
