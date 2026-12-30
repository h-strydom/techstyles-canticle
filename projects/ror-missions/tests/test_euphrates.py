"""Lord of the Euphrates: when the two Aramaean towns first attack (4344)."""

import pytest

from ror_missions.settings import MINUTE, all_settings, numbers

EUPHRATES = all_settings()["voices-of-babylon-7"]


@pytest.mark.parametrize(("level", "minute"), [("standard", 18), ("moderate", 12), ("hard", 9)])
def test_red_does_not_attack_before_minute_12_on_moderate(level: str, minute: int) -> None:
    """The person, 2026-12-29: "red attacks to early". Four men came at minute 8."""
    assert numbers(level, EUPHRATES["2"])["gl-first"] == minute * MINUTE
    assert numbers(level, EUPHRATES["2"])["gl-wave-size"] == {"standard": 3, "moderate": 4, "hard": 5}[level]


def test_yellow_still_comes_at_minute_15() -> None:
    assert numbers("moderate", EUPHRATES["3"])["gl-first"] == 15 * MINUTE
    assert numbers("moderate", EUPHRATES["3"])["gl-landing-starts"] == 15 * MINUTE
