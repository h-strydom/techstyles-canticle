"""The first attacks of the Roman campaigns leave time to stand (4394).

The owner of The Mountain Temple: "Attack way to early, before 5min with a massive army (hard), can't even get 1 tower
up never mind train defenders".
"""

import pytest

from ror_missions.settings import MINUTE, SHARES, all_settings, numbers

ROMAN = ("the-rise-of-rome", "ave-caesar", "imperium-romanum", "enemies-of-rome", "the-first-punic-war")
MISSIONS = [name for name in all_settings() if name.startswith(ROMAN)]
# You start there in the Tool Age with a town, and the original does not say that somebody lands at once.
TOOL_AGE_SHORES = [("the-rise-of-rome-2", "2"), ("the-first-punic-war-2", "2")]


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize("mission", MISSIONS)
def test_no_two_opponents_of_yours_come_first_at_the_same_moment(mission: str, level: str) -> None:
    came: dict[int, str] = {}
    for number, settings in all_settings()[mission].items():
        if "foe" in settings or "follows" in settings.get("attack", {}):
            continue  # He goes for somebody else, or only after what you have taken.
        values = numbers(level, settings)
        firsts = {values[goal] for goal in ("gl-landing-starts",) if goal in values}
        if "attack" in settings:
            firsts.add(values["gl-first"])
        for first in firsts:
            assert came.setdefault(first, number) == number, f"{came[first]} and {number} at {first / MINUTE:.2f}"


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), TOOL_AGE_SHORES)
def test_nobody_lands_on_a_town_of_the_tool_age_in_the_first_ten_minutes(mission: str, number: str, level: str) -> None:
    assert numbers(level, all_settings()[mission][number])["gl-landing-starts"] >= 10 * MINUTE
