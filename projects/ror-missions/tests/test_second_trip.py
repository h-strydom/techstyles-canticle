"""On Hard a rich one who lands goes a second time right after the first (#4312: larger landings)."""

import itertools

import pytest
from mission_reading import rules
from script_model import facts
from script_model.opponents import opponent
from script_model.play import play
from script_model.state import Assumptions

GREECE = "glory-of-greece-5.2"
SOON = 300  # Seconds. So soon after the first trip the second has left.


def _gaps(level: str) -> list[int]:
    left = [each.second for each in play(opponent(GREECE), level, Assumptions()).left if each.group == "landing"]
    return [later - earlier for earlier, later in itertools.pairwise(left)]


def test_a_rich_one_goes_a_second_time_on_hard_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(facts, "STOCK", 2000)
    assert min(_gaps("hard")) < SOON
    assert min(_gaps("moderate")) >= SOON


def test_who_is_not_rich_keeps_one_trip() -> None:
    assert min(_gaps("hard")) >= SOON


def test_the_second_trip_asks_for_hard_and_for_food_that_lies() -> None:
    (begins,) = (rule for rule in rules(opponent(GREECE).text) if "(set-goal gl-trip 1)" in rule)
    assert "(difficulty <= 1)" in begins
    assert "(food-amount >= 1000)" in begins
