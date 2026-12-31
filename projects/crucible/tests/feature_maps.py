"""The maps that the tests of Divide and Pit look at."""

import functools
import math

from crucible.field import Field, Kind, Thing
from crucible.maps import make


@functools.cache
def of(kind: str, players: int = 2, seed: int = 3, **dials: str) -> Field:
    teams = tuple(n * 2 // players for n in range(players))
    return make.make(make.Spec(seed, kind, teams, dials))


def within(field: Field, start: Thing, kind: Kind, far: float) -> int:
    return sum(t.kind is kind and math.dist((t.x, t.y), (start.x, start.y)) <= far for t in field.things)
