"""What every player starts with, whatever the map."""

import math

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.seats import Seat

# Seen by a player who looks along the x axis, and placed as the game does it: two Villagers on one side of the Town
# Center and the third on the other, so that each side builds a House, and the Scout a little further out.
AT_HOME = ((Kind.VILLAGER, 5.5, -1.5), (Kind.VILLAGER, 5.5, 0.5), (Kind.VILLAGER, -5.5, 0.5), (Kind.SCOUT, 0.5, 7.5))


def put(canvas: Canvas, seat: Seat) -> None:
    """Place the Town Center of a seat, its Villagers and its Scout, turned by quarters towards the middle."""
    canvas.add(Kind.TOWN_CENTER, seat.x, seat.y, seat.player)
    quarters = round(seat.facing / (math.pi / 2)) % 4
    for kind, x, y in AT_HOME:
        dx, dy = x, y
        for _ in range(quarters):
            dx, dy = -dy, dx
        canvas.add(kind, seat.x + dx, seat.y + dy, seat.player)
