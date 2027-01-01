"""Every map with levels holds the amounts of its level, whatever its kind."""

import random

import pytest
from feature_maps import of

from crucible.field import Kind
from crucible.maps.canvas import Canvas
from crucible.maps.land import amounts, band
from crucible.maps.seats import SIZES, seats


@pytest.mark.parametrize("level", ["low", "normal", "high"])
@pytest.mark.parametrize("players", [2, 5])
def test_black_forest_holds_the_same_mines_as_the_table(players: int, level: str) -> None:
    field = of("black-forest-2", players, gold=level, stone=level)
    for kind, table in ((Kind.GOLD, amounts.GOLD), (Kind.STONE, amounts.STONE)):
        each = sum(table[level].near) + table[level].far
        assert sum(t.kind is kind for t in field.things) == each * players


@pytest.mark.parametrize("players", [3, 5, 8])
def test_a_forest_band_without_teams_holds_about_its_trees(players: int) -> None:
    for seed in range(3):
        rng = random.Random(seed)
        canvas = Canvas(rng, SIZES[players], seats(rng, tuple(range(players))))
        held = len(band.build(canvas, "forest", "2").zone)
        assert held < 1.15 * amounts.HELD_WOOD * players
