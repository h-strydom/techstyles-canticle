"""The two shapes that a map is drawn with: a patch with an uneven edge, and a winding way.

Each is described in a frame of its own, so that a turned copy of it has exactly the same edge.
"""

import math
import random
from collections.abc import Iterator
from dataclasses import dataclass, replace

Tile = tuple[int, int]
Point = tuple[float, float]


def turned(point: Point, angle: float) -> Point:
    """Turn a direction by an angle."""
    cos, sin = math.cos(angle), math.sin(angle)
    return point[0] * cos - point[1] * sin, point[0] * sin + point[1] * cos


def _jitter(x: float, y: float, seed: int) -> float:
    """Return a value from -0.5 to 0.5 that only the place and the seed decide."""
    mixed = (round(x) * 73856093 ^ round(y) * 19349663 ^ seed * 83492791) & 0xFFFFFFFF
    return ((mixed * 2654435761 >> 16) & 0xFFFF) / 0xFFFF - 0.5


@dataclass(frozen=True)
class Blob:
    """A rough circle. `waves` bend its edge: (number of bumps, strength, where they begin)."""

    x: float
    y: float
    radius: float
    waves: tuple[tuple[int, float, float], ...]
    seed: int
    angle: float = 0.0

    @staticmethod
    def of(rng: random.Random, centre: Point, radius: float, *, rough: float = 0.18) -> "Blob":
        """Return a blob with an edge of its own."""
        waves = tuple((bumps, rng.uniform(0, rough), rng.uniform(0, math.tau)) for bumps in (2, 3, 5))
        return Blob(centre[0], centre[1], radius, waves, rng.randrange(1 << 30))

    def around(self, middle: float, angle: float) -> "Blob":
        """Return the copy turned around the middle of the map."""
        dx, dy = turned((self.x - middle, self.y - middle), angle)
        return replace(self, x=middle + dx, y=middle + dy, angle=self.angle + angle)

    def tiles(self, size: int, *, grown: float = 0) -> Iterator[Tile]:
        """Give the tiles of the map that it covers."""
        reach = int(self.radius * 1.6 + grown) + 2
        for y in range(max(0, int(self.y) - reach), min(size, int(self.y) + reach + 1)):
            for x in range(max(0, int(self.x) - reach), min(size, int(self.x) + reach + 1)):
                u, v = turned((x + 0.5 - self.x, y + 0.5 - self.y), -self.angle)
                there = math.atan2(v, u)
                edge = self.radius * (1 + sum(s * math.sin(n * there + p) for n, s, p in self.waves)) + grown
                if math.hypot(u, v) <= edge + 1.4 * _jitter(u, v, self.seed):
                    yield x, y


def way(rng: random.Random, start: Point, end: Point, bend: Point, width: float) -> list[Blob]:
    """Return a winding way from one point to another, bent towards `start-to-end middle + bend`."""
    middle = ((start[0] + end[0]) / 2 + 2 * bend[0], (start[1] + end[1]) / 2 + 2 * bend[1])
    steps = int((math.dist(start, middle) + math.dist(middle, end)) / 2) + 1
    found: list[Blob] = []
    phase, sway = rng.uniform(0, math.tau), rng.uniform(2.0, 4.0)
    for number in range(steps + 1):
        t = number / steps
        x, y = ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(start, middle, end, strict=True))
        aside = sway * math.sin(phase + 9 * t) * math.sin(math.pi * t)
        found.append(Blob.of(rng, (x + aside, y - aside), width / 2 * rng.uniform(0.8, 1.35), rough=0.15))
    return found
