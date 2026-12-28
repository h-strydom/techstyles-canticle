"""The forest at the edge of a map. It is round, and repeats once per player, so that no start has more of it."""

import math
import random
from dataclasses import dataclass

from crucible.maps.seats import Seat
from crucible.maps.shapes import Tile, jitter

BEYOND = 20  # tiles from the ring of starts to the forest, more or less


@dataclass(frozen=True)
class Rim:
    """Where the forest at the edge begins, seen from the middle of the map."""

    middle: float
    radius: float
    waves: tuple[tuple[int, float], ...]  # (number of bumps, tiles)
    first: float  # the direction of the first start

    @staticmethod
    def of(rng: random.Random, size: int, seats: tuple[Seat, ...]) -> "Rim":
        """Return a rim with an uneven depth."""
        first = seats[0]
        ring = math.dist((first.x, first.y), (size / 2, size / 2))
        # Each wave is nothing in the direction of a start, so that the forest is as far behind every one.
        waves = tuple(
            # A whole number of bumps for each player, about as many all around as `bumps` says.
            (len(seats) * math.ceil(bumps / len(seats)), rng.choice((-1, 1)) * rng.uniform(deep / 2, deep))
            for bumps, deep in ((3, 3.0), (7, 2.5), (15, 2.0), (27, 1.5))
        )
        return Rim(size / 2, ring + BEYOND, waves, first.angle)

    def depth_at(self, angle: float) -> float:
        """Return the distance from the middle at which the forest begins in this direction."""
        turn = angle - self.first
        return round(self.radius + sum(high * math.sin(n * turn) for n, high in self.waves), 6)

    def covers(self, tile: Tile, *, margin: float = 0) -> bool:
        """Say whether a tile lies in the forest, or less than `margin` in front of it."""
        dx, dy = tile[0] + 0.5 - self.middle, tile[1] + 0.5 - self.middle
        ragged = 2.0 * jitter(dx, dy, len(self.waves))
        return round(math.hypot(dx, dy), 6) > self.depth_at(round(math.atan2(dy, dx), 9)) + ragged - margin
