"""Reads the scripts and triggers of The Rise of Rome: whom they attack, who lands, and who stays."""

import re

import pytest
from campaign import Campaign

from ror_missions import changes, settings
from ror_missions.names import object_name
from ror_missions.settings import numbers
from ror_missions.shores import beach, camp

CAMPAIGN = "the-rise-of-rome"
OURS = Campaign(CAMPAIGN)
MISSIONS = OURS.missions
BEACH = 2


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def test_everybody_who_wants_something_has_settings_and_guards_have_none() -> None:
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"1": [2, 3, 4, 5, 6, 7], "2": [2], "3": [2], "4": [2, 3], "5": [3], "6": [2, 3, 4, 5]}


@pytest.mark.parametrize(("mission", "players"), [("3", [3, 4]), ("5", [2])])
def test_the_guards_stand_guard(mission: str, players: list[int]) -> None:
    scenario = OURS.ended(mission)
    guards = [each for each in scenario.trigger_manager.triggers if each.name.endswith("stands guard")]
    assert [each.effects[0].source_player for each in guards] == players


def test_only_pyrrhus_lands() -> None:
    lands = {
        (mission, player.number)
        for mission, original in MISSIONS.items()
        for player in original.players[1:]
        if "gl-landing-step" in OURS.script(mission, player.number)
    }
    assert lands == {("2", 2)}


def test_pyrrhus_lands_on_a_beach_beside_the_town_of_the_harbour() -> None:
    original = MISSIONS["2"]
    x, y = beach(original, original.players[1])
    assert original.terrain[y * original.width + x] == BEACH
    home_x, home_y = camp(original)
    assert abs(x - home_x) + abs(y - home_y) < 20
    text = OURS.script("2", 2)
    assert f"(set-goal gl-beach-x {x})" in text
    assert f"(set-goal gl-inland-y {home_y})" in text


def test_the_times_of_a_landing_follow_the_level() -> None:
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-2"]["2"]) for level in settings.SHARES]
    assert [each["gl-landing-starts"] for each in levels] == [810, 540, 405]
    assert [each["gl-landing-holds"] for each in levels] == [5, 8, 11]
    assert "(up-modify-goal gl-landing-at g:= gl-landing-starts)" in OURS.script("2", 2).replace("c:", "g:")


def test_a_wave_by_land_leaves_those_who_are_ashore() -> None:
    (leaves,) = (rule for rule in _rules(OURS.script("2", 2)) if "up-create-group 0 gl-wave-size" in rule)
    assert "(up-set-target-point gl-shore-x)" in leaves
    assert leaves.index("up-remove-objects 1 44 < 40") < leaves.index("up-create-group")


@pytest.mark.parametrize(("mission", "number"), [("2", 2), ("6", 3)])
def test_warships_leave_beside_an_army(mission: str, number: int) -> None:
    text = OURS.script(mission, number)
    assert "(up-create-group 0 gl-fleet-size c: fleet)" in text
    assert "(up-create-group 0 gl-wave-size c: wave)" in text


def test_the_roman_fleet_of_mithridates_goes_for_pontus_and_not_for_the_person() -> None:
    focused = re.findall(r"sn-focus-player-number (\d+)", OURS.script("6", 5))
    assert focused == ["1", "3"]  # The general part first, and his own after it.


def test_syracuse_comes_by_sea_alone() -> None:
    (leaves,) = (rule for rule in _rules(OURS.script("3", 2)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\S+)", leaves) == ["922"]


@pytest.mark.parametrize(("level", "size"), [("standard", 12), ("moderate", 18), ("hard", 36)])
def test_the_gauls_come_by_half_or_all_at_once(level: str, size: int) -> None:
    his = settings.all_settings()[f"{CAMPAIGN}-1"]["7"]
    assert numbers(level, his)["gl-wave-size"] == size
    assert "trains" not in his
    soldiers = [each for each in MISSIONS["1"].players[6].objects if object_name(each.kind) != "Flare"]
    assert len(soldiers) == 36


def test_you_lose_zama_when_scipio_dies_and_win_the_birth_of_rome_with_twelve_towers() -> None:
    scenario = OURS.ended("5")
    assert any(each.name.endswith("Scipio is dead") for each in scenario.trigger_manager.triggers)
    assert len(MISSIONS["1"].players[0].conditions) == 12


def test_macedonia_cannot_found_a_town_and_nobody_builds_a_wonder_without_a_use_for_it() -> None:
    assert "Town Center" in MISSIONS["6"].players[1].switched_off
    for number in ("1", "2", "3", "5", "6"):
        players = changes.on_top_of(MISSIONS[number], f"{CAMPAIGN}-{number}").players
        assert all("Wonder" in player.switched_off for player in players)
