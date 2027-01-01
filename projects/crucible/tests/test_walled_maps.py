"""Walls take room from a map: what a dial gives still has to find its place, and the way out stays open."""

import math
import random

import pytest
from feature_maps import of

from crucible.field import Field, Kind
from crucible.maps import make, walls
from crucible.maps.canvas import Canvas
from crucible.maps.land.check import feature_problems
from crucible.maps.land.feature import Feature
from crucible.maps.seats import seats


def _trees(field: Field) -> int:
    return sum(t.kind is Kind.TREE for t in field.things)


@pytest.mark.parametrize("start", ["palisade", "stone"])
@pytest.mark.parametrize("players", [2, 3])
def test_a_walled_wooded_pit_is_drawn_and_holds_its_wood(players: int, start: str) -> None:
    for seed in range(4):
        walled = of("pit", players, seed=seed, centre="wood", start=start)
        assert _trees(walled) > 0.8 * _trees(of("pit", players, seed=seed, centre="wood"))


@pytest.mark.parametrize("seed", [42, 506, 509, 512, 521])
def test_low_food_behind_walls_is_drawn_for_five(seed: int) -> None:
    dials = {"start": "palisade", "food": "low", "stone": "high", "relics": "high", "developed": "military"}
    assert make.make(make.Spec(seed, "arabia-2", (0, 0, 0, 1, 1), dials))


def _duel_with_a_slot(wide: int) -> Field:
    """Two walled starts, each shut in by a thicket but for one slot of `wide` tiles."""
    rng = random.Random(1)
    canvas = Canvas(rng, 120, seats(rng, (1, 2)))
    shape = walls.Shape.of(rng)
    for seat in canvas.seats:
        canvas.add(Kind.TOWN_CENTER, seat.x, seat.y, seat.player)
        walls.build(canvas, seat, "stone", shape)
    for seat in canvas.seats:
        x, y = int(seat.x), int(seat.y)
        outward = -1 if x < canvas.size / 2 else 1
        for dx in range(-28, 29):
            for dy in range(-28, 29):
                slot = dx * outward < 0 and 0 <= dy < wide
                if 26 <= math.hypot(dx, dy) < 28.5 and not slot:  # round, as the walls are
                    canvas.add(Kind.TREE, x + dx + 0.5, y + dy + 0.5, margin=0)
    return Field(canvas.size, tuple(canvas.things), teams=(0, 1))


@pytest.mark.parametrize(("wide", "open_enough"), [(2, False), (4, True)])
def test_the_way_out_of_walls_is_at_least_three_tiles_wide(wide: int, open_enough: bool) -> None:
    found = list(feature_problems(_duel_with_a_slot(wide), Feature()))
    assert (not found) == open_enough, found
