"""Attacks come more often where a town stands behind them (#4285).

The person saw most of an army stand around its buildings, between waves that came every four and a half minutes.
"""

import pytest

from ror_missions.settings import MINUTE, SHARES, Settings, all_settings, numbers

# The sheets say 6 minutes for Siege in Canaan, 6 for Trade, 6 for the Coup, and 8 for a weak town.
CANAAN = ("ascent-of-egypt-12", "2")
AS_BEFORE = [("ascent-of-egypt-7", "3"), ("yamato-6", "2"), ("imperium-romanum-4", "4"), ("ascent-of-egypt-6", "2")]


def _his(mission: str, number: str) -> Settings:
    return all_settings()[mission][number]


def test_the_waves_of_a_town_come_more_often() -> None:
    pauses = {level: numbers(level, _his(*CANAAN))["gl-pause"] for level in SHARES}
    assert pauses == {
        "standard": round(7.2 * MINUTE),
        "moderate": 4 * MINUTE,
        "hard": 2.5 * MINUTE,
    }  # Half of what Hard had.


@pytest.mark.parametrize(("mission", "number"), AS_BEFORE)
def test_who_keeps_the_pace_of_his_sheet_or_has_a_weak_town_keeps_his_times(mission: str, number: str) -> None:
    his = _his(mission, number)
    pause = his.get("attack", {}).get("pause", 5)
    for level, share in SHARES.items():
        assert numbers(level, his)["gl-pause"] == round(pause * share.minutes * MINUTE), level


def test_no_pause_comes_under_two_and_a_half_minutes_unless_the_sheet_says_less() -> None:
    for mission, players in all_settings().items():
        for number, his in players.items():
            if "town" not in his or "attack" not in his or "follows" in his.get("attack", {}):
                continue
            for level, share in SHARES.items():
                own = his.get("levels", {}).get(level, {}).get("pause")
                sheet = own if own is not None else his.get("attack", {}).get("pause", 5) * share.minutes
                least = min(sheet, 2.5) * MINUTE
                assert least - 1 <= numbers(level, his)["gl-pause"] <= sheet * MINUTE + 1, (mission, number, level)


def test_landings_come_more_often_too() -> None:
    his = _his("imperium-romanum-1", "2")
    assert numbers("moderate", his)["gl-landing-rests"] == 4 * MINUTE  # 6 minutes by the sheet.
    assert numbers("moderate", his)["gl-landing-starts"] == his.get("landing", {}).get("first", 0) * MINUTE
