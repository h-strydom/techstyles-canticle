"""What a version of a civilization costs, and what to say when that is more than its room.

A piece in its own civilization is free in every version, and taking one out pays nothing back.
"""

from collections.abc import Sequence

from crucible.complexity.levels import Levels
from crucible.complexity.load import Prices
from crucible.complexity.stands import Stands

# The quarters that Finer Pieces takes off the extra of a higher version, by its level.
_FINER_QUARTERS = (0, 1, 2)
_LEAST_AFTER_FINER = 5  # The owner: the upgrade makes the penalty less, never nothing.
_GRAND_DESIGN = 20


def _surcharge(prices: Prices, levels: Levels, stands: Stands) -> int:
    if stands.version == "normal":
        return 0
    extra = prices.extras[stands.piece.key][stands.version]
    if not levels.finer_pieces:
        return extra
    left = 4 - _FINER_QUARTERS[levels.finer_pieces]
    return max(-(-extra * left // 4), _LEAST_AFTER_FINER)


def price(prices: Prices, levels: Levels, stands: Stands) -> int:
    """Give what a piece takes of the room. A bonus that counts twice takes its price a second time."""
    once = prices.costs[stands.piece.key] + _surcharge(prices, levels, stands)
    return once * (int(stands.borrowed) + int(stands.twice))


def total(prices: Prices, levels: Levels, stands: Sequence[Stands]) -> int:
    return sum(price(prices, levels, each) for each in stands)


def room(prices: Prices, levels: Levels, civ: str) -> int:
    return prices.rooms[civ] + _GRAND_DESIGN * levels.grand_design


def short(before: int, after: int, room: int) -> str:
    """Say why a change from `before` to `after` is refused, or nothing. Over the room it may still get cheaper."""
    if after <= room or after <= before:
        return ""
    return f"Complexity: needs {after - before}, {max(room - before, 0)} left"


def over(used: int, room: int) -> str:
    """Say that a kept version is over its room, or nothing. It stays playable."""
    return f"Complexity {used} of {room}: over by {used - room}. It stays as it is." if used > room else ""
