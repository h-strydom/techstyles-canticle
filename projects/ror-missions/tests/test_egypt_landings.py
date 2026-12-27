"""The two missions of Egypt in which the owner saw soldiers come ashore: Naval Warfare and A Wonder of the World."""

import re

import pytest

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import LIGHT, all_settings, numbers

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
EGYPT = ("ascent-of-egypt-10", "ascent-of-egypt-11")
TRANSPORTS, WARSHIPS = "920", "922"  # Their classes.
SOLDIERS = ("Bowman", "Clubman", "Short Swordsman", "Stone Thrower")


def _script(mission: str) -> str:
    return script_for(wanted(MISSIONS[mission], mission, switched_on()), mission, 2)


@pytest.mark.parametrize("mission", EGYPT)
def test_soldiers_come_ashore_from_a_transport_that_he_has_or_trains(mission: str) -> None:
    text = _script(mission)
    assert "(up-target-point gl-beach-x 9 -1 -1)" in text
    assert all_settings()[mission]["2"].get("trains", {}).get("Light Transport") == 1


@pytest.mark.parametrize("mission", EGYPT)
@pytest.mark.parametrize("level", ["standard", "moderate", "hard"])
def test_he_has_enough_soldiers_to_fill_a_ship_beside_his_guards(mission: str, level: str) -> None:
    his = all_settings()[mission]["2"]
    wanted_ = numbers(level, his)
    soldiers = sum(
        wanted_[f"gl-wanted-{place}"] for place, name in enumerate(his.get("trains", {}), start=1) if name in SOLDIERS
    )
    assert soldiers - his.get("landing", {}).get("guards", 0) >= LIGHT


@pytest.mark.parametrize("mission", EGYPT)
def test_his_ship_waits_where_those_who_stand_at_the_start_can_board(mission: str) -> None:
    plan = all_settings()[mission]["2"].get("landing", {})
    (x, y), near = plan.get("harbour", [0, 0]), plan.get("near", 30)
    him = MISSIONS[mission].players[1]
    soldiers = [each for each in him.objects if object_name(each.kind) in (*SOLDIERS, "Barracks")]
    assert soldiers
    assert all((each.x - x) ** 2 + (each.y - y) ** 2 <= near**2 for each in soldiers)


@pytest.mark.parametrize("mission", EGYPT)
def test_the_waves_of_ships_and_the_transport_leave_each_other_alone(mission: str) -> None:
    for rule in _script(mission).split("(defrule")[1:]:
        picked = set(re.findall(r"up-find-local c: (\S+)", rule))
        if "up-create-group 0 0 c: wave" in rule:
            assert TRANSPORTS not in picked
        if "gl-landing" in rule or "gl-beach" in rule:
            assert WARSHIPS not in picked


def test_the_artifact_of_the_libyans_keeps_a_guard() -> None:
    assert all_settings()["ascent-of-egypt-10"]["2"].get("landing", {}).get("guards", 0) > 0
    assert "(up-get-point-distance gl-post-x gl-guard-x gl-guarded)" in _script("ascent-of-egypt-10")


def test_the_canaanites_land_as_often_as_their_sheet_says_and_more_often_on_a_higher_level() -> None:
    """The sheet: 5 to 10 soldiers, three or four times, and after that only ships. One ship holds 5."""
    voyages = [numbers(level, all_settings()["ascent-of-egypt-11"]["2"]) for level in ("standard", "moderate", "hard")]
    times = [each["gl-landing-times"] for each in voyages]
    assert times == sorted(times)
    assert times[0] < times[-1]
    assert all(3 <= each <= 4 * 2 for each in times)  # Up to 4 landings of 2 voyages.
    for earlier in ("gl-landing-starts", "gl-landing-rests"):
        assert voyages[0][earlier] > voyages[1][earlier] > voyages[2][earlier]
    rules = _script("ascent-of-egypt-11").split("(defrule")[1:]
    (waits,) = (rule for rule in rules if "(set-goal gl-landing-step 1)" in rule)
    assert "(up-compare-goal gl-landing-left > 0)" in waits
    (counts,) = (rule for rule in rules if "(up-modify-goal gl-landing-left c:- 1)" in rule)
    assert "(goal gl-landing-step 3)" in counts  # A voyage counts once, when the ship sails.


def test_the_libyans_land_as_long_as_they_can_pay() -> None:
    assert "gl-landing-left" not in _script("ascent-of-egypt-10")
