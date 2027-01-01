"""What lies far from all starts: the far piles of gold and stone, and the Relics."""

import math

from crucible.field import Kind
from crucible.maps import terrain
from crucible.maps.archetype import Archetype
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.dials import Dials
from crucible.maps.land import amounts
from crucible.maps.land.levels import levels
from crucible.maps.shapes import Tile, turned

AWAY = 36  # tiles that a far pile keeps from every start
RELIC_AWAY = (32, 26, 20, 14)  # the game keeps 32; a small or closed map has less room


def piles(canvas: Canvas, archetype: Archetype, dials: Dials) -> None:
    """Put the far pile of each resource, one for each player."""
    level = levels(dials)
    for kind, count in (
        (Kind.GOLD, amounts.GOLD[level["gold"]].far),
        (Kind.STONE, amounts.STONE[level["stone"]].far),
    ):
        if not count:
            continue
        for attempt in range(40):
            point = terrain.somewhere(canvas, AWAY - attempt // 8 * 3, inner=terrain.wild_from(canvas, archetype))
            if terrain.piles(canvas, kind, count, point, 1.0):
                break
        else:
            raise NoPlaceError


def _clear(canvas: Canvas, tiles: list[Tile], away: float) -> bool:
    apart = len(set(tiles)) == len(tiles)
    far = all(math.dist((x + 0.5, y + 0.5), (s.x, s.y)) >= away for x, y in tiles for s in canvas.seats)
    return apart and far and all(canvas.free(tile) for tile in tiles)


def spot(canvas: Canvas, turns: list[float], aways: tuple[int, ...], *, hollow: bool = False) -> list[Tile]:
    """Find one place that is free in each of its turns around the middle, as far from the starts as there is room.

    `hollow` leaves the hollow of a pit alone.
    """
    middle = canvas.size / 2
    for away in aways:
        for _ in range(150):
            out = (middle * 1.3 * math.sqrt(canvas.random.random()), 0.0)  # even over the land
            at = canvas.random.uniform(0, math.tau)
            found = [turned(out, at + turn) for turn in turns]
            tiles = [(int(middle + x), int(middle + y)) for x, y in found]
            if _clear(canvas, tiles, away) and not (hollow and canvas.pit & set(tiles)):
                return tiles
    raise NoPlaceError


def strew(canvas: Canvas, kind: Kind, total: int, aways: tuple[int, ...]) -> None:
    """Put about `total` single things on the map, the same number for each player, turned around the middle."""
    turns = [seat.angle - canvas.seats[0].angle for seat in canvas.seats]
    for _ in range(round(total / len(turns))):
        for x, y in spot(canvas, turns, aways, hollow=True):
            canvas.add(kind, x + 0.5, y + 0.5)


def relics(canvas: Canvas, level: str) -> None:
    """Put the Relics: the same number for each player, and the rest one by one."""
    count = len(canvas.seats)
    each, over = divmod(round(amounts.RELICS[canvas.size] * amounts.RELIC_STEP[level]), count)
    turns = [seat.angle - canvas.seats[0].angle for seat in canvas.seats]
    for _ in range(each):
        for x, y in spot(canvas, turns, RELIC_AWAY):
            canvas.add(Kind.RELIC, x + 0.5, y + 0.5)
    for _ in range(over):
        x, y = spot(canvas, [0.0], RELIC_AWAY)[0]
        canvas.add(Kind.RELIC, x + 0.5, y + 0.5)
