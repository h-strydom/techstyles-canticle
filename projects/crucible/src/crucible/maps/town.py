"""What every player starts with, whatever the map."""

import math

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.seats import Seat

# Three Villagers beside the Town Center and the Scout, seen by a player who looks along the x axis.
AT_HOME = ((Kind.VILLAGER, 2.5, -1.5), (Kind.VILLAGER, 2.5, -0.5), (Kind.VILLAGER, 2.5, 0.5), (Kind.SCOUT, 0.5, 3.5))


def put(canvas: Canvas, seat: Seat) -> None:
    """Place the Town Center of a seat, its Villagers and its Scout."""
    canvas.add(Kind.TOWN_CENTER, seat.x, seat.y, seat.player)
    # Three Villagers below the Town Center and the Scout beside it, turned by quarters towards the middle.
    quarters = round(seat.facing / (math.pi / 2)) % 4
    for kind, x, y in AT_HOME:
        dx, dy = x, y
        for _ in range(quarters):
            dx, dy = -dy, dx
        canvas.add(kind, seat.x + dx, seat.y + dy, seat.player)
