"""The map of ways to food far away (forage_ways.py): it is played once, so it must at least load."""

import math
from pathlib import Path

import pytest
from test_opponents import has_no_mistake

from ror_missions.forage_ways import FAR, WAYS, built, made, save, script_of_way


@pytest.mark.parametrize("number", range(len(WAYS)), ids=[each.name for each in WAYS])
def test_the_script_of_each_way_has_no_mistake_that_can_be_seen(number: int) -> None:
    has_no_mistake(script_of_way(number))


def test_every_town_has_bushes_of_its_own_far_from_home_and_no_food_near(tmp_path: Path) -> None:
    original = made()
    centers = [player.objects[0] for player in original.players[1:]]
    bushes = [each for each in original.neutral if each.kind == original.neutral[0].kind]
    assert len(bushes) == 8 * len(WAYS)
    for place, center in enumerate(centers):
        own = bushes[8 * place : 8 * place + 8]
        assert all(FAR - 1 <= math.dist((each.x, each.y), (center.x, center.y)) <= FAR + 4 for each in own)
        assert min(math.dist((each.x, each.y), (center.x, center.y)) for each in bushes) >= FAR - 1
    assert len(built().player_manager.players) > len(WAYS) + 1
    assert save(tmp_path).exists()
