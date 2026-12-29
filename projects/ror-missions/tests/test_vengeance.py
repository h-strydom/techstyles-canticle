"""Vengeance: the Hittite Army attacks over water.

The user, 2026-12-29: "purple never attacks with it's ships or lands", then "let it attack with ships at least". A guide
had said that it practically never comes, and his word replaces that.
"""

from functools import cache

import pytest
from script_model.opponents import opponent
from script_model.play import Record, play
from script_model.state import Assumptions

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.shores import _sea as sea
from ror_missions.shores import camp, shore

PURPLE = "voices-of-babylon-3.4"
MINUTE = 60


@cache
def _waves(level: str) -> Record:
    return play(opponent(PURPLE), level, Assumptions())


def _sails(level: str) -> list[tuple[int, int]]:
    return [(each.second, each.size) for each in _waves(level).left if each.group == "wave"]


@pytest.mark.parametrize(
    ("level", "earliest", "latest", "first", "largest"),
    [("standard", 21, 25, 1, 4), ("moderate", 14, 17, 2, 6), ("hard", 10, 13, 3, 8)],
)
def test_his_ships_come_sooner_and_larger_the_harder_the_level(
    level: str, earliest: int, latest: int, first: int, largest: int
) -> None:
    sails = _sails(level)
    assert len(sails) >= 3
    assert earliest * MINUTE <= sails[0][0] <= latest * MINUTE
    assert sails[0][1] == first
    assert max(men for _, men in sails) <= largest


def test_his_water_is_the_water_at_your_camp() -> None:
    mission = {short_name(each): each for each in all_missions(KEPT)}["voices-of-babylon-3"]
    original = load(mission)
    purple = next(each for each in original.players if each.number == 4)
    assert purple.name == "Hittite Army"
    assert shore(original, purple) in set(sea(original, purple))
    x, y = camp(original)
    assert min(max(abs(x - a), abs(y - b)) for a, b in sea(original, purple)) <= 16
