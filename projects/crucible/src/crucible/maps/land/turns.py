"""How what stands around a start is turned from one player to the next."""

import math

from crucible.maps.seats import Seat


def frame(seat: Seat, *, walled: bool) -> float:
    """Return the way that the start of a seat looks.

    A wall turns by quarters, so behind one all else has to turn with it, or one player has less than another.
    """
    return round(seat.facing / (math.pi / 2)) * math.pi / 2 if walled else seat.facing
