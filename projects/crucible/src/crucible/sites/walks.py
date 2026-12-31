"""How far every tile is on foot from a start, fast enough to ask for each player.

The same steps as `maps.walk.distances`, in whole numbers on one flat list: a step over a side counts 5 and over a
corner 7, and no step squeezes between two blocked tiles.
"""

from collections.abc import Iterable

from crucible.maps.shapes import Tile

SIDE, CORNER = 5, 7
NEVER = 1 << 30
_WHEEL = CORNER + 1


class Ground:
    """The open tiles of a map, with a blocked rim around them so that no step needs to ask where the map ends."""

    def __init__(self, size: int, blocked: set[Tile]) -> None:
        self.wide: int = size + 2
        self.shut: bytearray = bytearray([1]) * (self.wide * self.wide)
        for y in range(size):
            row = (y + 1) * self.wide + 1
            self.shut[row : row + size] = bytes(size)
        for x, y in blocked:
            if 0 <= x < size and 0 <= y < size:
                self.shut[(y + 1) * self.wide + x + 1] = 1

    def index(self, tile: Tile) -> int:
        """Return where a tile of the map lies in the list."""
        return (tile[1] + 1) * self.wide + tile[0] + 1

    def walk(self, starts: Iterable[Tile]) -> list[int]:
        """Return the length of the way to every tile, `NEVER` where there is none."""
        wide, shut = self.wide, self.shut
        found = [NEVER] * len(shut)
        wheel: list[list[int]] = [[] for _ in range(_WHEEL)]
        for start in map(self.index, starts):
            if not shut[start]:
                found[start] = 0
                wheel[0].append(start)
        waiting, length = len(wheel[0]), 0
        sides = (1, -1, wide, -wide)
        corners = tuple((dx + dy, dx, dy) for dx in (1, -1) for dy in (wide, -wide))
        while waiting:
            here_now = wheel[length % _WHEEL]
            waiting -= len(here_now)
            for here in here_now:
                if found[here] != length:
                    continue
                for step in sides:
                    there = here + step
                    if not shut[there] and length + SIDE < found[there]:
                        found[there] = length + SIDE
                        wheel[(length + SIDE) % _WHEEL].append(there)
                        waiting += 1
                for step, across, down in corners:
                    there = here + step
                    if not (shut[there] or shut[here + across] or shut[here + down]) and length + CORNER < found[there]:
                        found[there] = length + CORNER
                        wheel[(length + CORNER) % _WHEEL].append(there)
                        waiting += 1
            here_now.clear()
            length += 1
        return found
