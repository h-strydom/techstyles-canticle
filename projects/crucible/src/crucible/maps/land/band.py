"""The band that divides a map: from the middle to the edge between each two neighbours of different teams.

Two teams get one line across the map, bent where they differ in size. Without teams each player gets a slice, and
the lines meet in the middle. So the band can be had for every number of players.
"""

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.land import amounts, rock
from crucible.maps.land.course import Course, borders
from crucible.maps.land.feature import Feature
from crucible.maps.land.passages import is_open, openings
from crucible.maps.shapes import Tile

FOREST_HALF = (2.5, 7.0)  # least and most tiles from the middle of a forest band to its side
ROCK_HALF = 2.0  # of a band of cliff or mines
NOTCH = 2  # tiles beside a forest band that take nothing
CLEAN = 5  # tiles beside the band without other forest
NO_CLIFF = 14  # tiles from the band without loose cliffs


def _half(canvas: Canvas, course: Course) -> float:
    """Return how far a forest reaches to each side, so that it holds about its trees."""
    length = sum(course.length(angle) for angle in course.arms)
    return min(FOREST_HALF[1], max(FOREST_HALF[0], amounts.HELD_WOOD * len(canvas.seats) / (1.6 * length)))


def build(canvas: Canvas, band: str, passages: str) -> Feature:
    """Lay the band and keep its passages open: nothing is put there and no forest grows there."""
    course = Course(canvas.size, borders(canvas), canvas.random.uniform(0, 6.283), canvas.random.uniform(34, 52))
    ways = openings(canvas, course, passages)
    half = _half(canvas, course) if band == "forest" else ROCK_HALF
    clear = {(x, y) for x in range(canvas.size) for y in range(canvas.size) if is_open((x, y), ways, half)}
    held: set[Tile] = set()
    if band == "forest":
        held = course.within(half, ragged=min(1.8, half - 1.5)) - clear - canvas.taken  # no tree grows on a wall
        canvas.forest |= held
        # A pile in a notch of the ragged edge would be shut in by trees that stay.
        canvas.taken |= course.within(half + NOTCH) - held
    else:
        if band == "cliffs":
            rock.bare(canvas, course, ways)
        else:
            held = rock.mines(canvas, course, ways, band, clear)
        rock.seal(canvas, course, clear)
    # So that the band reads as one, and no wood beside a passage narrows it.
    canvas.keep(clear | course.within(half + CLEAN), 0)
    canvas.taken |= clear
    kind = {"forest": Kind.TREE, "gold": Kind.GOLD, "stone": Kind.STONE}.get(band)
    return Feature(kind, frozenset(held), frozenset(course.within(NO_CLIFF)))
