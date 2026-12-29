"""Farming: the food of Lower Egypt rises evenly to its 2000, so that the line on the screen says how long is left.

Try 58 (2026-12-29, Moderate, nobody disturbs him): it had 1684 food at 10:38, and then held at about 1750 until minute
40. The food that the line showed said nothing about the time.
"""

from functools import cache

import pytest
from race_model import course

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Player
from ror_missions.settings import SHARES, Settings, all_settings, numbers

MISSION = "ascent-of-egypt-6"
ORIGINAL = next(load(mission) for mission in all_missions(KEPT) if short_name(mission) == MISSION)
AMOUNT = 2000
AHEAD = 300  # Food. So far before the pace he may be, a little more than one step of the line.
BEHIND = 400  # Food. So far behind he may fall with nobody in his way: a wave of soldiers at once.
# Minutes: as approved, and no more than two sooner (#4333).
ARRIVES = {"standard": (58, 62.5), "moderate": (38, 42.5), "hard": (28, 32.5)}


def start_of(player: Player, his: Settings) -> dict[str, int]:
    names = [object_name(thing.kind) for thing in player.objects]
    return {
        "food": player.food + his.get("town", {}).get("food", 0),
        "wood": player.wood + his.get("town", {}).get("wood", 0),
        "villagers": names.count("Villager"),
        "farms": names.count("Farm"),
        "markets": names.count("Market"),
        "soldiers": names.count("Axeman") + names.count("Clubman"),
    }


@cache
def _course(level: str) -> list[float]:
    built = wanted(ORIGINAL, MISSION, switched_on())
    his = all_settings()[MISSION]["2"]
    return course(his, level, start_of(built.players[1], his), script_for(built, MISSION, 2))


def _pace(level: str, second: int) -> float:
    """Give the food that the line should stand at: nothing until he begins to save, then evenly to all of it."""
    found = numbers(level, all_settings()[MISSION]["2"])
    begins, ends = found["gl-keeps-from"], found["gl-keeps-end"]
    return min(AMOUNT, AMOUNT * max(0, second - begins) / (ends - begins))


@pytest.mark.parametrize("level", SHARES)
def test_he_is_never_far_ahead_of_the_pace(level: str) -> None:
    ahead = max((food - _pace(level, second), second) for second, food in enumerate(_course(level)[:-1]))
    assert ahead[0] <= AHEAD, f"{ahead[0]:.0f} food ahead at second {ahead[1]}"


@pytest.mark.parametrize("level", SHARES)
def test_left_alone_he_keeps_up_with_the_pace(level: str) -> None:
    behind = max((_pace(level, second) - food, second) for second, food in enumerate(_course(level)))
    assert behind[0] <= BEHIND, f"{behind[0]:.0f} food behind at second {behind[1]}"


@pytest.mark.parametrize("level", SHARES)
def test_he_has_all_of_it_at_the_approved_minute(level: str) -> None:
    soonest, latest = ARRIVES[level]
    assert soonest <= (len(_course(level)) - 1) / 60 <= latest
