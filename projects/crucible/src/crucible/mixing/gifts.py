"""What a battle gives the player for his civilization, for `give.scenario.add` as the test bench uses it."""

from dataclasses import replace

from crucible.give.commands import commands
from crucible.give.model import Command
from crucible.give.take import effects_of, removal
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.places import in_order, standing
from crucible.mixing.stock import Stock


def gifts(stock: Stock, mixing: Mixing, mix: Mix, finest: str = "perfect") -> list[Command]:
    """Give first what takes the swapped own pieces away, then what stands in their place."""
    places = in_order(standing(stock, mixing, mix, finest), mix)
    changed = [each for each in places if each.changed]
    found = [c for place in changed for e in removal(place.own) for c in commands(stock.catalogue, e)]
    for place in changed:
        for effect in effects_of(replace(place.piece, age=place.age), place.version):
            found += commands(stock.catalogue, effect)
    return found
