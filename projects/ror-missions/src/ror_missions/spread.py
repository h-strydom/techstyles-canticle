"""Moves the pins of a campaign apart until no pin and no name lies on another, and keeps all of them on the page.

The way to do it and the numbers are those of the owner's older tool (`campaign_maps.py` in aoe2-de-ror-reimagined),
whose screens ran in the game. All places are in the 3840 x 2160 units of the screen.
"""

from dataclasses import dataclass, replace
from itertools import combinations
from math import hypot

from ror_missions.book import MARGIN, PAGE, Point

BORDER = 0.2  # The part of a pin on each side of its picture that is empty.
NAME_HEIGHT = 70
FROM_THE_EDGE = 0.7  # So much of its size a pin keeps between its middle and the edge of the page.
ROUNDS, STEP = 300, 10

type Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class Placed:
    """A pin with its name: the middle of the pin, its size, and where the name lies from its upper left corner."""

    centre: Point
    size: int
    name_at: Point
    name_width: float

    def moved(self, x: float, y: float) -> "Placed":
        return replace(self, centre=(self.centre[0] + x, self.centre[1] + y))

    def boxes(self) -> tuple[Box, Box]:
        x, y = (each - self.size / 2 for each in self.centre)
        empty = self.size * BORDER
        name_x, name_y = x + self.name_at[0], y + self.name_at[1]
        return (
            (x + empty, y + empty, x + self.size - empty, y + self.size - empty),
            (name_x, name_y, name_x + self.name_width, name_y + NAME_HEIGHT),
        )


def _shared(one: Box, other: Box) -> Point:
    return min(one[2], other[2]) - max(one[0], other[0]), min(one[3], other[3]) - max(one[1], other[1])


def overlap(one: Placed, other: Placed) -> Point | None:
    """Return the width and the height of the largest piece that two pins or names share, or nothing."""
    shared = [_shared(mine, his) for mine in one.boxes() for his in other.boxes()]
    return max((each for each in shared if min(each) > 0), key=lambda each: each[0] * each[1], default=None)


def _apart(one: Placed, other: Placed, shared: Point) -> tuple[Placed, Placed]:
    """Move both half of the way, to the side where the way is shorter."""
    wide, high = shared
    if wide < high:
        x, y = (wide / 2 + 1) * (1 if other.centre[0] >= one.centre[0] else -1), 0.0
    else:
        x, y = 0.0, (high / 2 + 1) * (1 if other.centre[1] >= one.centre[1] else -1)
    return one.moved(-x, -y), other.moved(x, y)


def from_the_edge(point: Point) -> float:
    """Say how far a point lies inside the page. Outside of it the number is below 0."""
    corners = [(x - MARGIN, y) for x, y in PAGE]
    return min(
        ((x2 - x1) * (point[1] - y1) - (y2 - y1) * (point[0] - x1)) / hypot(x2 - x1, y2 - y1)
        for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1], strict=True)
    )


def _on_the_page(pin: Placed) -> Placed:
    """Move a pin towards the middle of the page until it is far enough from the edge."""
    middle = [sum(corner[axis] for corner in PAGE) / len(PAGE) for axis in (0, 1)]
    for _ in range(ROUNDS):
        if from_the_edge(pin.centre) >= pin.size * FROM_THE_EDGE:
            break
        x, y = middle[0] - MARGIN - pin.centre[0], middle[1] - pin.centre[1]
        way = hypot(x, y)
        pin = pin.moved(x / way * STEP, y / way * STEP)
    return pin


def spread(pins: list[Placed]) -> list[Placed]:
    """Return the pins at places where none lies on another. Whoever lies alone stays where he is."""
    pins = list(pins)
    for _ in range(ROUNDS):
        before = list(pins)
        for one, other in combinations(range(len(pins)), 2):
            if shared := overlap(pins[one], pins[other]):
                pins[one], pins[other] = _apart(pins[one], pins[other], shared)
        pins = [_on_the_page(pin) for pin in pins]
        if pins == before:
            break
    return pins
