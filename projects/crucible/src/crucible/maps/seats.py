"""Where the players start: evenly on a ring, those of one team beside each other."""

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

# The size of the map for each number of players: the sizes of the game from Tiny to Large.
SIZES = {2: 120, 3: 144, 4: 168, 5: 200, 6: 200, 7: 220, 8: 220}
EDGE = 24  # tiles from the ring of starts to the edge of the map, room for walls and what lies beyond them


@dataclass(frozen=True)
class Seat:
    """One start. `x` and `y` are the middle of the Town Center, `facing` looks at the middle of the map."""

    player: int
    team: int
    x: int
    y: int
    angle: float  # where it lies on the ring

    @property
    def facing(self) -> float:
        """Return the direction to the middle of the map."""
        return self.angle + math.pi


def seats(rng: random.Random, teams: Sequence[int], edge: int = EDGE) -> tuple[Seat, ...]:
    """Place the players in the order of the ring. Player n is in the team `teams[n - 1]`."""
    size = SIZES[len(teams)]
    ring = size / 2 - edge
    first = rng.uniform(0, math.tau)
    order = sorted(range(len(teams)), key=lambda n: (teams[n], n))
    found: list[Seat] = []
    for place, number in enumerate(order):
        angle = first + math.tau * place / len(teams)
        # Rounded twice, so that the last digit of a sine decides no tile.
        x, y = (round(round(size / 2 + ring * each, 6)) for each in (math.cos(angle), math.sin(angle)))
        found.append(Seat(number + 1, teams[number], x, y, angle))
    return tuple(found)
