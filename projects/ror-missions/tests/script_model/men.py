"""A man or ship of the player whose script runs: where he is, what he is told, and which mark he has."""

import math
from dataclasses import dataclass, field

UNMARKED = -2  # What a man reads who never had a mark, or whose mark was taken off (F-0052).

type Spot = tuple[float, float]


@dataclass(eq=False)
class Man:
    number: int  # In the order of his coming. A search finds our own the oldest first (an assumption).
    unit: int  # The id of the thing, such as 281 for a Clubman.
    name: str
    kind: int  # His class.
    x: float
    y: float
    flag: int = UNMARKED
    to: Spot | None = None
    ship: "Man | None" = None  # The transport that he walks to, or stands in.
    aboard: bool = False
    converted: bool = False  # A Priest of the person has him. Who led him may still hold him in a group.
    cargo: list["Man"] = field(default_factory=list)

    @property
    def at(self) -> Spot:
        return self.x, self.y


def walk(man: Man, seconds: int) -> None:
    """Move a tile in a second in a straight line, over water and through walls (ways are left out)."""
    if man.to is None:
        return
    far = math.dist(man.at, man.to)
    if far <= 2 * seconds:
        (man.x, man.y), man.to = man.to, None
        return
    man.x += (man.to[0] - man.x) / far * seconds
    man.y += (man.to[1] - man.y) / far * seconds
