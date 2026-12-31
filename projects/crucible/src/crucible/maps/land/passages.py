"""The ways through a band: how many the dial says, on the one line of two sides or on each arm of a star."""

import math

from crucible.maps.canvas import Canvas
from crucible.maps.land.course import OPENING, Course
from crucible.maps.shapes import Point, Tile

TWO_SIDES = 2
BENT = 0.35  # radians that the two arms may be off a straight line
THICK = 4  # tiles of a thin band that a round opening still has to reach past
# How far along its arm each passage lies, as a part of the way to the edge: for one line across, and for a star.
ACROSS = {"1": (0.0,), "2": (0.5,), "3": (0.0, 0.62)}
ARMS = {"1": (0.5,), "2": (0.34, 0.74), "3": (0.24, 0.53, 0.82)}

# The middle of a passage and the direction of its arm. A round one, in the corner of a bent line, has the sine of
# half the angle of that corner besides, which is 0 for a straight one.
Opening = tuple[Point, float, float]


def openings(canvas: Canvas, course: Course, passages: str) -> list[Opening]:
    """Choose where the passages lie, alike on all arms."""
    parts = (ACROSS if len(course.arms) == TWO_SIDES else ARMS)[passages]
    shift = canvas.random.uniform(-0.04, 0.04)
    found: list[Opening] = [
        (course.at(a, (part + shift if part else 0) * course.length(a)), a, 0.0) for a in course.arms for part in parts
    ]
    if len(course.arms) == TWO_SIDES and 0.0 in parts and _bends(course):
        # A straight way through the corner of a bent line crosses nothing, so the corner is opened all round.
        middle = course.at(course.arms[0], 0)
        found = [each for each in found if each[0] != middle]
        found.append((middle, 0.0, abs(math.sin((course.arms[0] - course.arms[1]) / 2))))
    return found


def _bends(course: Course) -> bool:
    one, other = course.arms
    return abs((one - other) % math.tau - math.pi) > BENT


def is_open(tile: Tile, found: list[Opening], half: float) -> bool:
    """Say whether a tile lies in a passage: a way straight through a band that reaches `half` to each side."""
    for (x, y), angle, corner in found:
        dx, dy = tile[0] + 0.5 - x, tile[1] + 0.5 - y
        if corner:
            # The sharper the corner, the further out its two sides leave room between them.
            if math.hypot(dx, dy) < (max(half, THICK) + OPENING / 2) / corner + OPENING / 2:
                return True
            continue
        along = dx * math.cos(angle) + dy * math.sin(angle)
        if abs(along) < OPENING and abs(dy * math.cos(angle) - dx * math.sin(angle)) < half + OPENING * 1.5:
            return True
    return False
