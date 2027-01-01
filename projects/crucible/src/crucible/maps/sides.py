"""The sides of a closed map. Allies share one large opening, and only what lies between two sides is a tunnel."""

from collections.abc import Sequence
from itertools import pairwise

from crucible.maps.seats import Seat
from crucible.maps.shapes import Point

_STEPS = 10  # between two starts; an even number, so that the middle of a side is one of them
_ALONG = range(1, _STEPS + 1)


def sides(seats: Sequence[Seat]) -> list[list[Seat]]:
    """Give the seats of each team, in the order of the ring."""
    found: dict[int, list[Seat]] = {}
    for seat in seats:
        found.setdefault(seat.team, []).append(seat)
    return list(found.values())


def halfway(one: Seat, other: Seat) -> Point:
    return (one.x + other.x) / 2, (one.y + other.y) / 2


def line(side: Sequence[Seat]) -> list[Point]:
    """Give points along the opening of a side, from the first start to the last."""
    found: list[Point] = [(side[0].x, side[0].y)]
    for one, other in pairwise(side):
        found += [(one.x + (other.x - one.x) * n / _STEPS, one.y + (other.y - one.y) * n / _STEPS) for n in _ALONG]
    return found


def heart(side: Sequence[Seat]) -> Point:
    """Give the middle of the opening of a side."""
    found = line(side)
    return found[len(found) // 2]
