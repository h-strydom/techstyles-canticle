"""Walls across the ways out of the opening of a side. Forest does the rest, as players wall a Black Forest."""

import math
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass

from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.seats import Seat
from crucible.maps.shapes import Point, Tile
from crucible.maps.sides import line
from crucible.maps.walk import around_tile, beside
from crucible.maps.walls import KINDS

NEAREST, FURTHEST = 24, 33  # tiles from the Town Center at which a way may be shut
ASIDE = 4  # tiles that a wall may stand nearer or further out, to be shorter
GATE = 4  # tiles of a gate, so the least that a wall is long
LONGEST = 24
OFF_LINE = 10  # tiles to the side of the Town Center, from which a wall lies between it and what is beyond
BEYOND = 8  # tiles that the land inside may reach past the place where it was cut
CLEAR = 3  # tiles around a wall without lone trees and rocks


@dataclass(frozen=True)
class Wall:
    """A straight wall from forest to forest. `upright` is one along y, and `gate` are the tiles of its gate."""

    tiles: tuple[Tile, ...]
    gate: tuple[Tile, ...]
    upright: bool


def _away(places: Sequence[Point], tile: Tile) -> float:
    return min(math.dist((tile[0] + 0.5, tile[1] + 0.5), place) for place in places)


def _groups(tiles: set[Tile]) -> Iterator[list[Tile]]:
    """Give the tiles in groups that touch, corners too."""
    left = set(tiles)
    while left:
        group = [min(left)]
        left.remove(group[0])
        for tile in group:
            near = left & set(around_tile(tile))
            left -= near
            group.extend(sorted(near))
        yield group


def _gate(canvas: Canvas, wall: list[Tile], *, upright: bool) -> tuple[Tile, ...] | None:
    """Return the place for a gate that is open on both sides, as near to the middle of the wall as there is one."""
    dx, dy = (1, 0) if upright else (0, 1)

    def is_open(tile: Tile) -> bool:
        return not any(tile in shut for shut in (canvas.forest, canvas.water, canvas.taken))

    places = [tuple(wall[at : at + GATE]) for at in range(len(wall) - GATE + 1)]
    fits = [p for p in places if all(is_open((x + s * dx, y + s * dy)) for x, y in p for s in (1, -1))]
    middle = (len(wall) - GATE) / 2
    return min(fits, key=lambda place: abs(wall.index(place[0]) - middle), default=None)


def _line(canvas: Canvas, tile: Tile, *, upright: bool) -> Wall | None:
    """Draw a wall through a tile until it meets forest at both ends."""
    if tile in canvas.forest:
        return None
    dx, dy = (0, 1) if upright else (1, 0)
    found = [tile]
    for sign in (1, -1):
        x, y = tile
        while len(found) <= LONGEST:
            x, y = x + sign * dx, y + sign * dy
            if (x, y) in canvas.forest or not (0 <= x < canvas.size and 0 <= y < canvas.size):
                break
            found.append((x, y))
    if not GATE <= len(found) <= LONGEST or not all(map(canvas.free, found)):
        return None
    found.sort()
    gate = _gate(canvas, found, upright=upright)
    return Wall(tuple(found), gate, upright) if gate else None


def _across(canvas: Canvas, places: Sequence[Point], way: list[Tile]) -> Wall | None:
    """Return the shortest wall across a way near these tiles of it."""
    x, y = (round(sum(axis) / len(way)) for axis in zip(*way, strict=True))
    near_x, near_y = min(places, key=lambda place: math.dist((x, y), place))
    ahead = (1 if x > near_x else -1, 1 if y > near_y else -1)
    found = [
        _line(canvas, (x + step * ahead[0], y) if upright else (x, y + step * ahead[1]), upright=upright)
        for upright in (True, False)
        for step in range(-ASIDE, ASIDE + 1)
        # In line with the Town Center, a wall would run along the way and not across it.
        if (abs(x - near_x) if upright else abs(y - near_y)) + step >= OFF_LINE
    ]
    return min((wall for wall in found if wall), key=lambda wall: (len(wall.tiles), wall.tiles), default=None)


def _walked(land: set[Tile], start: Tile) -> set[Tile]:
    """Return the tiles of this land that a way leads to."""
    found, todo = {start}, [start]
    while todo:
        for tile in beside(todo.pop()):
            if tile in land and tile not in found:
                found.add(tile)
                todo.append(tile)
    return found


def _shut(canvas: Canvas, side: Sequence[Seat], far: int, land: Mapping[Tile, float]) -> list[Wall] | None:
    """Shut every way that leads further out than this, or none. `land` says how far out each open tile is."""
    home, places = (side[0].x + 2, side[0].y), line(side)
    outside = {tile for tile, away in land.items() if far <= away < far + 1.5}
    inside = _walked(set(land) - outside, home)
    ways = {tile for tile in outside if inside & set(around_tile(tile))}
    walls: list[Wall] = []
    for way in _groups(ways):
        if all(land[tile] <= far + BEYOND for tile in _walked(set(land) - inside, way[0])):
            continue  # a bay, which leads nowhere
        wall = _across(canvas, places, way)
        if wall is None:
            return None
        walls.append(wall)
    tiles = [tile for wall in walls for tile in wall.tiles]
    if len(set(tiles)) < len(tiles):
        return None
    within = _walked(set(land) - set(tiles), home)
    return walls if all(land[tile] <= far + BEYOND for tile in within) else None


def _land(canvas: Canvas, side: Sequence[Seat]) -> dict[Tile, float]:
    """Return the open tiles as far out as it matters, each with how far out it is."""
    far, places = FURTHEST + BEYOND + 2, line(side)
    size = range(canvas.size)
    shut = canvas.forest | canvas.water
    away = {(x, y): _away(places, (x, y)) for x in size for y in size if (x, y) not in shut}
    return {tile: found for tile, found in away.items() if found <= far * math.sqrt(2)}


def build(canvas: Canvas, side: Sequence[Seat], start: str) -> None:
    """Wall off every way into the opening of a side where that takes the least wall, with a gate in the middle.

    A wall belongs to whoever of them starts nearest to it.

    Raises:
        NoPlaceError: a way is too wide everywhere, or something stands in it.
    """
    land = _land(canvas, side)
    tried = [walls for far in range(NEAREST, FURTHEST + 1) if (walls := _shut(canvas, side, far, land))]
    if not tried:
        raise NoPlaceError
    kind, along_x, along_y = KINDS[start]
    for wall in min(tried, key=lambda walls: sum(len(each.tiles) for each in walls)):
        x, y = wall.gate[GATE // 2]
        owner = min(side, key=lambda seat: (math.dist((x, y), (seat.x, seat.y)), seat.player)).player
        if wall.upright:
            canvas.add(along_y, x + 0.5, y, owner)
        else:
            canvas.add(along_x, x, y + 0.5, owner)
        for a, b in wall.tiles:
            if (a, b) not in wall.gate:
                canvas.add(kind, a + 0.5, b + 0.5, owner, margin=0)
        canvas.keep(wall.tiles, CLEAR)
