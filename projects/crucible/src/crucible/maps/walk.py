"""Ways on foot: which tiles can be reached, and how far they are."""

import heapq
from collections.abc import Iterable

from crucible.maps.shapes import Tile

SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
CORNERS = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def beside(tile: Tile) -> Iterable[Tile]:
    """Give the four tiles that share a side with this one."""
    x, y = tile
    return ((x + dx, y + dy) for dx, dy in SIDES)


def around_tile(tile: Tile) -> Iterable[Tile]:
    """Give the eight tiles that touch this one, corners too."""
    x, y = tile
    return ((x + dx, y + dy) for dx, dy in (*SIDES, *CORNERS))


def reachable(size: int, blocked: set[Tile], starts: Iterable[Tile]) -> set[Tile]:
    """Return the free tiles that a way leads to, without squeezing through corners."""
    found = {(x, y) for x, y in starts if 0 <= x < size and 0 <= y < size and (x, y) not in blocked}
    todo = list(found)
    while todo:
        x, y = todo.pop()
        # Written out, as a map is walked many times and this is where it takes its time.
        for tile in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if tile not in found and tile not in blocked and 0 <= tile[0] < size and 0 <= tile[1] < size:
                found.add(tile)
                todo.append(tile)
    return found


def distances(size: int, blocked: set[Tile], starts: Iterable[Tile], far: float) -> dict[Tile, float]:
    """Return how far each free tile is on foot, up to `far`. A step over a corner counts 1.4."""
    found: dict[Tile, float] = {}
    todo = [(0.0, tile) for tile in starts if tile not in blocked]
    heapq.heapify(todo)
    while todo:
        length, (x, y) = heapq.heappop(todo)
        if (x, y) in found:
            continue
        found[x, y] = length
        steps = [(dx, dy, 1.0) for dx, dy in SIDES]
        steps += [(dx, dy, 1.4) for dx, dy in CORNERS if (x + dx, y) not in blocked and (x, y + dy) not in blocked]
        for dx, dy, cost in steps:
            tile = (x + dx, y + dy)
            inside = 0 <= tile[0] < size and 0 <= tile[1] < size
            if inside and tile not in blocked and tile not in found and length + cost <= far:
                heapq.heappush(todo, (length + cost, tile))
    return found


def way_to(size: int, blocked: set[Tile], starts: Iterable[Tile], goals: set[Tile]) -> float:
    """Return the length of the shortest way from the starts to one of the goals, infinity for none."""
    seen: set[Tile] = set()
    todo = [(0.0, tile) for tile in starts if tile not in blocked]
    heapq.heapify(todo)
    while todo:
        length, (x, y) = heapq.heappop(todo)
        if (x, y) in goals:
            return length
        if (x, y) in seen:
            continue
        seen.add((x, y))
        for dx, dy in (*SIDES, *CORNERS):
            tile = (x + dx, y + dy)
            if tile in seen or tile in blocked or not (0 <= tile[0] < size and 0 <= tile[1] < size):
                continue
            if dx and dy and ((x + dx, y) in blocked or (x, y + dy) in blocked):
                continue
            heapq.heappush(todo, (length + (1.4 if dx and dy else 1.0), tile))
    return float("inf")
