"""Reads the scripts and triggers of The Rise of Rome: whom they attack, who lands, and who stays."""

import re

import pytest
from campaign import Campaign

from ror_missions import changes, settings
from ror_missions.camps import BUILDINGS
from ror_missions.names import object_name
from ror_missions.settings import numbers
from ror_missions.shores import beaches, camp

CAMPAIGN = "the-rise-of-rome"
OURS = Campaign(CAMPAIGN)
MISSIONS = OURS.missions
BEACH = 2
AIM = (r"set-goal gl-off-x (\d+)\)", r"\(set-goal gl-off-y (\d+)\)", r"\(up-set-target-point gl-off-x\)")
ACROSS = r"\s+".join((*AIM, r"\(up-remove-objects 2 44 < (\d+)"))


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
    x, y = beaches(original, original.players[1])[0]
    assert original.terrain[y * original.width + x] == BEACH
    home_x, home_y = camp(original)
    assert abs(x - home_x) + abs(y - home_y) < 20
    text = OURS.script("2", 2)
    assert f"(set-goal gl-beach-x {x})" in text
    assert f"(set-goal gl-inland-y {home_y})" in text


def test_the_times_of_a_landing_follow_the_level() -> None:
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-2"]["2"]) for level in settings.SHARES]
    easy, moderate, hard = (each["gl-landing-starts"] for each in levels)
    assert easy > moderate > hard
    assert [each["gl-landing-holds"] for each in levels] == [5, 8, 10]
    assert "(up-modify-goal gl-landing-at g:= gl-landing-starts)" in OURS.script("2", 2).replace("c:", "g:")


def test_a_wave_by_land_leaves_those_who_are_ashore() -> None:
    """The search and the group are in several rules, because one would be too long."""
    rules = _rules(OURS.script("2", 2))
    (leaves,) = (place for place, rule in enumerate(rules) if "up-create-group 0 0 c: wave" in rule)
    facts = rules[leaves].partition("=>")[0]
    picks = "".join(rule.partition("=>")[2] for rule in rules[: leaves + 1] if rule.partition("=>")[0] == facts)
    assert "(up-set-target-point gl-shore-x)" in picks
    assert "up-remove-objects 1 44 g:< gl-ashore" in picks


@pytest.mark.parametrize(("mission", "number"), [("2", 2), ("6", 3)])
def test_warships_leave_beside_an_army(mission: str, number: int) -> None:
    text = OURS.script(mission, number)
    assert "(up-create-group 0 0 c: fleet)" in text
    assert "(up-create-group 0 0 c: wave)" in text


def test_the_roman_fleet_of_mithridates_goes_for_pontus_and_not_for_the_person() -> None:
    focused = re.findall(r"sn-focus-player-number (\d+)", OURS.script("6", 5))
    assert focused == ["1", "3"]  # The general part first, and his own after it.


def test_syracuse_comes_by_sea_alone() -> None:
    picks = [rule for rule in _rules(OURS.script("3", 2)) if "up-create-group 0 0 c: wave" in rule]
    assert picks  # Each wave, and the last attack (gives_up.py).
    assert all(re.findall(r"up-find-local c: (\S+)", rule) == ["922"] for rule in picks)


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


def test_the_land_waves_of_pyrrhus_aim_only_at_what_they_reach_on_foot() -> None:
    original, text = MISSIONS["2"], OURS.script("2", 2)
    circles = [(int(found[1]), int(found[2]), int(found[3])) for found in re.finditer(ACROSS, text)]
    buildings = [each for each in original.players[0].objects if object_name(each.kind) in BUILDINGS]
    island = [each for each in buildings if each.x < 90 and each.y > 100 and object_name(each.kind) != "Dock"]
    east = [each for each in buildings if each.x > 125]
    assert island
    assert east
    for thing, cut in [*((each, True) for each in island), *((each, False) for each in east)]:
        near = [1 for x, y, far in circles if (thing.x - x) ** 2 + (thing.y - y) ** 2 < far**2]
        assert bool(near) == cut, (thing.x, thing.y)


def test_the_roman_fleet_leaves_again_after_a_lost_ship() -> None:
    his = settings.all_settings()[f"{CAMPAIGN}-6"]["5"]
    assert [numbers(level, his)["gl-smallest"] for level in settings.SHARES] == [1, 1, 1]


def test_centurions_and_elephants_come_to_carthage_while_the_camps_stand() -> None:
    scenario = OURS.ended("5")
    sent = [each for each in scenario.trigger_manager.triggers if each.name.startswith("from the camps")]
    assert len(sent) == 2
    for trigger in sent:
        assert trigger.looping
        assert any(effect.source_player == 3 for effect in trigger.effects)
        kinds = [condition.unit_object for condition in trigger.conditions if condition.inverted == 1]
        assert len(kinds) == 1
    created = {effect.object_list_unit_id for each in sent for effect in each.effects if effect.source_player == 3}
    assert {359, 1134} <= created
