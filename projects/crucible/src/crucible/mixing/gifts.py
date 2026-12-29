"""What a battle gives the player for his mix, for `give.scenario.add` as the test bench uses it."""

from crucible.give.commands import Command, commands
from crucible.give.take import effects_of, removal
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.places import in_order, standing
from crucible.mixing.prices import Prices
from crucible.mixing.stock import Stock
from crucible.mixing.together import sets, winners


def gifts(stock: Stock, prices: Prices, mixing: Mixing, mix: Mix) -> list[Command]:
    """Give first what takes the swapped own pieces away, then what stands in their place."""
    places = in_order(standing(stock, prices, mixing, mix), mix)
    changed = [each for each in places if each.changed]
    counts = winners(places)
    found = [c for place in changed for e in removal(place.own) for c in commands(stock.catalogue, e)]
    for place in changed:
        for effect in effects_of(place.piece, place.version):
            setting = sets(effect)
            if setting is None or counts[setting] == place.piece.key:
                found += commands(stock.catalogue, effect)
    return found
