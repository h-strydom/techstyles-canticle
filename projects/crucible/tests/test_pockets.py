"""A pile that forest shuts in is opened, also where the starts are walled."""

import random

from crucible.field import Kind
from crucible.maps import walls
from crucible.maps.canvas import Canvas
from crucible.maps.land.pockets import open_up
from crucible.maps.seats import seats
from crucible.maps.walk import reachable


def test_a_shut_in_pile_outside_the_walls_is_opened() -> None:
    rng = random.Random(1)
    canvas = Canvas(rng, 120, seats(rng, (1, 2)))
    seat = canvas.seats[0]
    canvas.add(Kind.TOWN_CENTER, seat.x, seat.y, seat.player)
    walls.build(canvas, seat, "stone", walls.Shape.of(rng))
    pile = (60, 60)
    canvas.add(Kind.GOLD, pile[0] + 0.5, pile[1] + 0.5)
    canvas.forest = {(x, y) for x in range(56, 65) for y in range(56, 65) if abs(x - 60) > 2 or abs(y - 60) > 2}

    open_up(canvas, frozenset())

    walls_only = {tile for t in canvas.things if t.kind is Kind.WALL for tile in t.tiles()}
    assert pile in reachable(canvas.size, walls_only | canvas.forest, [(5, 5)])
