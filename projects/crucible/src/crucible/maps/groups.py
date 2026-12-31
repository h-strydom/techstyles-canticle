"""Puts the groups around the starts. A group is designed once, and then turned to each player.

The design is in a frame where the player looks along the x axis. So all players get the same objects in the same
shape at the same distance, only turned.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace

from crucible.field import Kind
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.seats import Seat
from crucible.maps.shapes import Point, Tile, turned
from crucible.maps.start import Group
from crucible.maps.walls import RADIUS

SEARCH = 4  # tiles that a group may be moved for one player, when something stands in the way


@dataclass(frozen=True)
class Design:
    """One group: where it lies from the Town Center, and the tiles of its shape around that place."""

    group: Group
    at: Point
    shape: tuple[Tile, ...]


def _shape(canvas: Canvas, count: int, *, loose: bool) -> tuple[Tile, ...]:
    found = [(0, 0)]
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1))
    if loose:
        steps = (*steps, (2, 1), (-2, -1), (1, -2), (-1, 2))
    while len(found) < count:
        # Growing from the first tiles keeps a group round instead of long.
        x, y = found[int(len(found) * canvas.random.random() ** 2)]
        dx, dy = canvas.random.choice(steps)
        if (x + dx, y + dy) not in found:
            found.append((x + dx, y + dy))
    return tuple(found)


def _disc(canvas: Canvas, count: int) -> tuple[Tile, ...]:
    """Return the tiles of a round shape with a rough edge."""
    reach = range(-int(math.sqrt(count)) - 1, int(math.sqrt(count)) + 2)
    rough = [(math.hypot(x, y) + canvas.random.uniform(0, 1.2), (x, y)) for x in reach for y in reach]
    return tuple(tile for _, tile in sorted(rough)[:count])


def _bounded(group: Group, *, walled: bool, reach: float) -> Group:
    """Keep a group inside the walls or beyond them, and inside what a start has room for."""
    if walled and group.outside:
        return replace(group, near=RADIUS + 4, far=RADIUS + 8)
    limit = min(reach, RADIUS - 3) if walled else reach
    return replace(group, near=min(group.near, limit - 7), far=min(group.far, limit))


def _room_behind(canvas: Canvas) -> float:
    """Return how far behind a start objects can lie, the same for all."""
    if canvas.rim is None:
        return canvas.edge - 3
    first = canvas.seats[0]
    ring = math.dist((first.x, first.y), (canvas.size / 2, canvas.size / 2))
    return min(canvas.edge - 3, canvas.rim.depth_at(first.angle) - ring - 4)


def _placed(canvas: Canvas, groups: Sequence[Group], gap: float) -> list[Design] | None:
    """Put each group where it keeps a gap to those before it. None when one found no place."""
    found: list[Design] = []
    for group in groups:
        radius = math.sqrt(group.count) * (1.0 if group.loose else 0.6)
        for _ in range(100):
            angle, distance = canvas.random.uniform(0, math.tau), canvas.random.uniform(group.near, group.far)
            at = turned((distance, 0), angle)
            if -at[0] > _room_behind(canvas):  # behind a start the map ends soon
                continue
            apart = (gap / 2 if group.kind is Kind.TREE else gap) + radius
            if all(math.dist(at, o.at) >= apart + math.sqrt(o.group.count) * 0.6 for o in found):
                shape = (
                    _disc(canvas, group.count) if group.kind is None else _shape(canvas, group.count, loose=group.loose)
                )
                found.append(Design(group, at, shape))
                break
        else:
            return None
    return found


def design(canvas: Canvas, groups: Sequence[Group], *, walled: bool, reach: float) -> list[Design]:
    """Choose where each group lies, so that no two are close together.

    Raises:
        NoPlaceError: the groups found no places.
    """
    # The large ones first, and lone trees last, which fit anywhere.
    wanted = sorted((_bounded(each, walled=walled, reach=reach) for each in groups), key=lambda g: -g.count)
    for attempt in range(8):
        found = _placed(canvas, wanted, (2.5 if walled else 4.0) - attempt * 0.2)
        if found is not None:
            return found
    raise NoPlaceError


def _quarter(tile: Tile, quarters: int) -> Tile:
    x, y = tile
    for _ in range(quarters % 4):
        x, y = -y, x
    return x, y


def _spiral(quarters: int, far: int) -> list[Tile]:
    steps = range(-far, far + 1)
    near = sorted(((x, y) for x in steps for y in steps), key=lambda t: (math.hypot(*t), t))
    return [_quarter(step, quarters) for step in near]


def stamp(canvas: Canvas, seat: Seat, designs: Sequence[Design], facing: float | None = None) -> None:
    """Put the designed groups around one start, turned as the seat looks unless `facing` says otherwise.

    Raises:
        NoPlaceError: a group does not fit, also not a few tiles aside.
    """
    facing = seat.facing if facing is None else facing
    quarters = round(facing / (math.pi / 2))
    for each in designs:
        dx, dy = turned(each.at, facing)
        anchor = (math.floor(seat.x + dx), math.floor(seat.y + dy))
        shape = [_quarter(tile, quarters) for tile in each.shape]
        fits = canvas.free_for_water if each.group.kind is None else canvas.free
        for sx, sy in _spiral(quarters, SEARCH * (3 if each.group.kind is None else 1)):
            tiles = [(anchor[0] + sx + x, anchor[1] + sy + y) for x, y in shape]
            if all(fits(tile) for tile in tiles):
                break
        else:
            raise NoPlaceError
        if each.group.kind is None:
            canvas.flood(tiles)
            continue
        for x, y in tiles:
            canvas.add(each.group.kind, x + 0.5, y + 0.5, margin=2)
