"""Farming: the farmers of Lower Egypt stay on their Farms all mission long (#4333).

The owner, 2026-12-29: "Keeps on removing all villagers off food." Seen in version 758 on Moderate: from 6:30 to 15:30
nobody farmed.
"""

from functools import cache
from itertools import pairwise

import pytest
from race_model import course_and_shares
from test_egypt_race import MISSION, ORIGINAL, start_of

from ror_missions.comfort import switched_on
from ror_missions.layout import wanted
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings, numbers

FROM = 3 * 60


@cache
def _played(level: str) -> tuple[list[float], list[int], list[float]]:
    """Give the food, the share of food and the wood at each second, left alone."""
    built = wanted(ORIGINAL, MISSION, switched_on())
    his = all_settings()[MISSION]["2"]
    return course_and_shares(his, level, start_of(built.players[1], his), script_for(built, MISSION, 2))


def _farmers(level: str, share: int) -> float:
    return numbers(level, all_settings()[MISSION]["2"])["gl-villagers-wanted"] * share / 100


@pytest.mark.parametrize("level", SHARES)
def test_half_of_his_farmers_or_more_are_on_food_at_every_minute(level: str) -> None:
    half = numbers(level, all_settings()[MISSION]["2"])["gl-farms-wanted"] / 2
    fewest = min((_farmers(level, share), second) for second, share in enumerate(_played(level)[1]) if second >= FROM)
    assert round(fewest[0]) >= int(half), f"{fewest[0]:.1f} farmers at second {fewest[1]}"


@pytest.mark.parametrize("level", SHARES)
def test_the_number_on_food_changes_by_one_or_two_and_about_once_a_minute_at_most(level: str) -> None:
    shares = _played(level)[1]
    changes = [(second, b - a) for second, (a, b) in enumerate(pairwise(shares), start=1) if a != b and second > 1]
    assert all(abs(_farmers(level, by)) <= 2 for _, by in changes), changes
    assert all(later - earlier >= 55 for (earlier, _), (later, _) in pairwise(changes)), changes


@pytest.mark.parametrize("level", SHARES)
def test_the_line_does_not_fall_but_for_a_paid_wave(level: str) -> None:
    food = _played(level)[0]
    minutes = food[::60]
    assert max(a - b for a, b in pairwise(minutes)) <= 200  # Three soldiers of a wave, and a villager.


@pytest.mark.parametrize("level", SHARES)
def test_he_does_not_pile_up_wood_without_end(level: str) -> None:
    assert max(_played(level)[2]) < 5000
