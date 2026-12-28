"""Finds the side of the water on which the person starts, as areas that a trigger can ask about.

A side is a large piece of land that feet can walk, and every tile nearer to it than to another large piece: trees that
are cut down leave ground to build on, and it belongs to the bank that it is on. The areas cover the land of that side
and nothing of the land of another one. They may run over open water, so that a few of them are enough, but not so close
to the other land that a Dock of that bank is in them.
"""

from collections import Counter, deque

from ror_missions.camps import SCENERY
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.reach import CLOSED, Ground, pieces

LARGE = 200  # Tiles. A smaller piece is a pocket between trees or cliffs, and no side of its own.
DOCK = 3  # Tiles of water from a bank that a Dock of it may stand on.

type Area = tuple[int, int, int, int]  # x1, y1, x2, y2, all inside it.


def start_side(original: Original, person: Player) -> list[Area]:
    """Give the areas of the side on which his Town Center stands at the start.

    None of them holds his Flag, so that it is never counted as a building of his there.
    """
    width = original.width
    sides = _sides(original)
    water = [piece != CLOSED for piece in pieces(_ground(original), "ship")]
    (center, *_) = (thing for thing in person.objects if object_name(thing.kind) == "Town Center")
    home = sides[int(center.y) * width + int(center.x)]
    other = {place for place, side in enumerate(sides) if side != home and not water[place]}
    banks = {place for near in other for place in _around(near, DOCK, width)}
    scenery = {int(t.y) * width + int(t.x) for t in person.objects if object_name(t.kind) in SCENERY}
    allowed = {place for place in range(width * width) if not (water[place] and place in banks)} - other - scenery
    need = {place for place in allowed if sides[place] == home and not water[place]}
    return _areas(need, allowed, width)


def _around(place: int, far: int, width: int) -> list[int]:
    x, y = place % width, place // width
    xs, ys = range(max(0, x - far), min(width, x + far + 1)), range(max(0, y - far), min(width, y + far + 1))
    return [near_y * width + near_x for near_x in xs for near_y in ys]


def _ground(original: Original) -> Ground:
    things = [(e.kind, e.x, e.y) for e in original.neutral]
    return Ground("original", original.width, original.terrain, things)


def _sides(original: Original) -> list[int]:
    """Give each tile the large piece of land that is nearest to it."""
    width = original.width
    land = pieces(_ground(original), "foot")
    size = Counter(land)
    sides = [piece if piece != CLOSED and size[piece] >= LARGE else CLOSED for piece in land]
    due = deque(place for place, side in enumerate(sides) if side != CLOSED)
    while due:
        place = due.popleft()
        x, y = place % width, place // width
        for near_x, near_y in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= near_x < width and 0 <= near_y < width and sides[near_y * width + near_x] == CLOSED:
                sides[near_y * width + near_x] = sides[place]
                due.append(near_y * width + near_x)
    return sides


def _areas(need: set[int], allowed: set[int], width: int) -> list[Area]:
    """Cover the tiles that are needed with rectangles of allowed tiles, the largest first."""
    areas = list[Area]()
    left = set(need)
    while left:
        tried = [*sorted(left)[::7], min(left)]
        _, area = max((_largest(allowed, left, place, width) for place in tried), key=lambda found: found[0])
        areas.append(area)
        x1, y1, x2, y2 = area
        left -= {y * width + x for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)}
    return areas


def _largest(tiles: set[int], left: set[int], place: int, width: int) -> tuple[int, Area]:
    """Grow a rectangle of allowed tiles from one tile, and give how many not yet covered tiles it holds."""
    x1 = x2 = place % width
    y1 = y2 = place // width

    def fits(xs: range, ys: range) -> bool:
        return all(0 <= x < width and y * width + x in tiles for x in xs for y in ys)

    grown = True
    while grown:
        grown = False
        if fits(range(x1 - 1, x1), range(y1, y2 + 1)):
            x1, grown = x1 - 1, True
        if fits(range(x2 + 1, x2 + 2), range(y1, y2 + 1)):
            x2, grown = x2 + 1, True
        if fits(range(x1, x2 + 1), range(y1 - 1, y1)):
            y1, grown = y1 - 1, True
        if fits(range(x1, x2 + 1), range(y2 + 1, y2 + 2)):
            y2, grown = y2 + 1, True
    held = sum(y * width + x in left for x in range(x1, x2 + 1) for y in range(y1, y2 + 1))
    return held, (x1, y1, x2, y2)
