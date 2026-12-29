"""Colonization of Ionia: the owner saw that the Luwians and the pirates built no base, and hardly ever attacked."""

import pytest
from mission_reading import ended

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.opponents import script_for
from ror_missions.settings import MINUTE, SHARES, all_settings, numbers

MISSION = "glory-of-greece-5"
MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
THEIRS = (2, 3)  # The Luwians and the Aegean Pirates.
A_VILLAGER, FIRST_VILLAGERS = 50, 4  # Food.
A_SECOND = 0.4  # What a villager brings, as settings.py guesses it for a Wonder.
# Wood, food and gold of the data of Return of Rome.
SHIP_WOOD, TRANSPORT_WOOD, SWORDSMAN = 135, 150, {"food": 35, "gold": 15}
SOLDIERS_FOOD_AT_MOST = 50  # A Clubman costs 50, a Short Swordsman 35.


def _script(number: int) -> str:
    mission = MISSIONS[MISSION]
    return script_for(wanted(mission, MISSION, switched_on()), MISSION, number)


def _his(number: int):
    return all_settings()[MISSION][str(number)]


def _a_minute(level: str, number: int, resource: int) -> float:
    town = _his(number).get("town", {})
    return (
        numbers(level, _his(number))["gl-villagers-wanted"]
        * town.get("gather", [0, 0, 0, 0])[resource]
        / 100
        * (A_SECOND * 60)
    )


@pytest.mark.parametrize("number", THEIRS)
def test_he_trains_villagers_from_what_he_starts_with(number: int) -> None:
    assert "(train villager-male)" in _script(number)
    assert MISSIONS[MISSION].players[number - 1].food >= FIRST_VILLAGERS * A_VILLAGER


@pytest.mark.parametrize("number", THEIRS)
@pytest.mark.parametrize("level", SHARES)
def test_his_villagers_pay_for_a_whole_wave_in_the_time_between_two(number: int, level: str) -> None:
    """By the pause of the sheet. Attacks that come sooner than that wait for the wood (#4285)."""
    values = numbers(level, _his(number))
    minutes = _his(number).get("attack", {}).get("pause", 5) * SHARES[level].minutes
    transport = TRANSPORT_WOOD if "landing" in _his(number) else 0
    assert _a_minute(level, number, 1) * minutes >= values["gl-largest"] * SHIP_WOOD + transport


@pytest.mark.parametrize("level", SHARES)
def test_the_luwians_pay_for_a_voyage_in_the_time_between_two(level: str) -> None:
    values = numbers(level, _his(2))
    minutes = values["gl-landing-rests"] / MINUTE
    assert _a_minute(level, 2, 0) * minutes >= values["gl-landing-holds"] * SOLDIERS_FOOD_AT_MOST
    assert _a_minute(level, 2, 2) * minutes >= values["gl-landing-holds"] * SWORDSMAN["gold"]


def test_the_luwians_land_in_your_camp_and_keep_guards_at_home() -> None:
    text = _script(2)
    assert "(up-target-point gl-beach-x 9 -1 -1)" in text
    assert _his(2).get("landing", {}).get("guards", 0) > 0
    assert next(iter(_his(2).get("trains", {}))) == "Light Transport"


@pytest.mark.parametrize(("level", "first"), [("moderate", 15), ("standard", 22.5), ("hard", 11.25)])
def test_the_luwians_come_no_later_than_minute_18_on_moderate(level: str, first: float) -> None:
    assert numbers(level, _his(2))["gl-first"] == round(first * MINUTE)


def test_the_pirates_hunt_your_boats_with_ever_more_ships() -> None:
    attack = _his(3).get("attack", {})
    assert attack.get("at") == ["boats"]
    assert attack.get("size", [0, 0])[1] > 4  # More than the 4 of before.
    assert "Fishing Boat" in _his(3).get("trains", {})


def test_no_dock_of_the_pirates_is_built_again() -> None:
    """The sheet: they build War Galleys from their Docks, and none when the Docks are gone."""
    assert "Dock" not in _his(3).get("town", {}).get("builds", {})


def test_the_pirates_get_food_for_enough_villagers_to_begin() -> None:
    """Ships wait for six villagers and farms for eight. No berries grow near their town, and nobody saw them hunt."""
    food = MISSIONS[MISSION].players[2].food + _his(3).get("town", {}).get("food", 0)
    assert food >= 8 * A_VILLAGER
    scenario, _ = ended(MISSION, MISSIONS[MISSION])
    given = [one for each in scenario.trigger_manager.triggers for one in each.effects if one.quantity == 200]
    assert [each.source_player for each in given] == [3]


@pytest.mark.parametrize("level", SHARES)
def test_enough_luwians_are_left_beside_the_guards_to_fill_a_ship(level: str) -> None:
    values = numbers(level, _his(2))
    place = list(_his(2).get("trains", {})).index("Short Swordsman") + 1
    guards = _his(2).get("landing", {}).get("guards", 0)
    assert values[f"gl-wanted-{place}"] - guards >= values["gl-landing-holds"] + 1
