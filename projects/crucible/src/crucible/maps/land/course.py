"""Where the arms of a band run: from the middle to the edge between neighbours of different teams, winding."""

import math
from dataclasses import dataclass

from crucible.maps.canvas import Canvas
from crucible.maps.shapes import Point, Tile, jitter

BEND = 3.5  # tiles that the band winds to each side
CALM = 14  # tiles from the middle over which the bends grow
OPENING = 6  # tiles from the middle of a passage to its ends, so that an army fits through


@dataclass(frozen=True)
class Course:
    """How the band winds. All arms wind alike, so that no side gets more of it."""

    size: int
    arms: tuple[float, ...]  # the direction of each
    phase: float
    wave: float  # tiles from one bend to the next but one

    def length(self, angle: float) -> float:
        """Return the way from the middle to the edge in this direction."""
        return self.size / 2 / max(abs(math.cos(angle)), abs(math.sin(angle)))

    def at(self, angle: float, far: float) -> Point:
        """Return the point of an arm this far from the middle, where the arms meet and do not bend."""
        aside = BEND * math.sin(math.tau * far / self.wave + self.phase) * min(1.0, far / CALM)
        cos, sin = math.cos(angle), math.sin(angle)
        x, y = self.size / 2 + far * cos - aside * sin, self.size / 2 + far * sin + aside * cos
        return round(x, 6), round(y, 6)

    def within(self, half: float, ragged: float = 0.0) -> set[Tile]:
        """Return the tiles that lie within `half` of an arm, with an edge as ragged as asked."""
        reach = range(-int(half) - 2, int(half) + 3)
        # A wide reach needs fewer points along the arm, as the circles around them still cover it.
        stride = max(1, int(half) // 3)
        found: set[Tile] = set()
        for angle in self.arms:
            for step in range(0, int(self.length(angle)) + stride + 1, stride):
                x, y = self.at(angle, step)
                column, row = int(x), int(y)
                for dx in reach:
                    for dy in reach:
                        a, b = column + dx, row + dy
                        if (a, b) in found or not (0 <= a < self.size and 0 <= b < self.size):
                            continue
                        far = half + ragged * jitter(a, b, 7) if ragged else half
                        if (a + 0.5 - x) ** 2 + (b + 0.5 - y) ** 2 <= far * far:
                            found.add((a, b))
        return found


def borders(canvas: Canvas) -> tuple[float, ...]:
    """Return the direction of each arm."""
    ring = sorted(canvas.seats, key=lambda s: (s.angle - canvas.seats[0].angle) % math.tau)
    pairs = zip(ring, [*ring[1:], ring[0]], strict=True)
    return tuple(a.angle + ((b.angle - a.angle) % math.tau) / 2 for a, b in pairs if a.team != b.team)
