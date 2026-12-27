"""Reads the scripts and triggers of Glory of Greece: whom they attack, what they wait for, and who stays."""

import re
from functools import cache

import pytest
from mission_reading import campaign_missions, ended, rules, sending

from ror_missions import settings
from ror_missions.changes import ENEMY, guards, on_top_of, storm
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.reach import Ground, pieces
from ror_missions.settings import numbers
from ror_missions.shores import camp
from scenarios.library import Scenario

CAMPAIGN = "glory-of-greece"
MISSIONS = campaign_missions(CAMPAIGN)
SOLDIERS = {"Phalanx", "Bowman", "Catapult"}


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], f"{CAMPAIGN}-{mission}", number)


@cache
def _ended(mission: str) -> tuple[Scenario, dict[int, int]]:
    return ended(f"{CAMPAIGN}-{mission}", MISSIONS[mission])


def _picked(number: int, mission: str, size: int) -> tuple[list[float], list[float]]:
    """Play the searches of a first wave on the map. Return how far from the goal those are who leave, and the nearest.

    A search gives at most as many of a class as it asks for, in the order of the map.
    """
    text = _script(mission, number)
    (leaves,) = (rule for rule in rules(text) if "up-create-group" in rule)
    goal = [_values(text, f"gl-camp-{axis}")[0] for axis in "xy"]
    classes = {906: {"Clubman", "Phalanx"}, 900: {"Bowman", "Improved Bowman"}}
    found: list[float] = []
    every: list[float] = []
    for found_one in re.finditer(r"up-find-local c: (\d+) ([cg]): (\S+?)\)", leaves):
        kind, how, most = (str(found_one[part]) for part in (1, 2, 3))
        his = [
            max(abs(thing.x - goal[0]), abs(thing.y - goal[1]))
            for thing in MISSIONS[mission].players[number - 1].objects
            if object_name(thing.kind) in classes.get(int(kind), set[str]())
        ]
        found += his[: int(most) if how == "c" else size]  # A goal here is the size of the wave.
        every += his
    assert every
    return sorted(found)[:size], sorted(every)[:size]


def _values(text: str, goal: str) -> list[int]:
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


def test_the_first_spartan_wave_is_the_nearest_men_of_all() -> None:
    """Cut to the size of the wave class by class, the nearest Phalanxes were left behind."""
    for size in (7, 16):
        picked, nearest = _picked(2, "6", size)
        assert picked == nearest


def test_the_scouts_of_tiryns_leave_first() -> None:
    (leaves,) = (rule for rule in rules(_script("2", 2)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\d+)", leaves)[0] == "448"
    (others,) = (rule for rule in rules(_script("1", 2)) if "up-create-group" in rule)
    assert "up-find-local c: 448 " not in others


def test_you_hear_again_before_the_wonder_of_lydia_wins() -> None:
    scenario, _ = _ended("8")
    (again,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("wins soon"))
    assert [each.quantity for each in again.conditions] == [800]
    assert [each.source_player for each in again.effects] == [1]


def test_everybody_with_a_wish_has_settings() -> None:
    """In Xenophon's March all four Persians are guards, and the game leads them."""
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"1": [2, 3, 4], "2": [2], "3": [2, 3], "4": [2], "5": [2, 3], "6": [2, 3], "8": [2, 3, 4]}
    assert set(MISSIONS) - set(named) == {"7"}


@pytest.mark.parametrize("number", [2, 3, 4])
def test_everybody_in_claiming_territory_goes_for_the_person(number: int) -> None:
    """They fight each other only when they meet (the owner, 2026-12-26). The game does that by itself."""
    focused = re.findall(r"sn-focus-player-number (\d+)", _script("1", number))
    assert set(focused) == {"1"}


def test_nothing_leaves_before_the_person_has_a_town() -> None:
    text = _script("3", 2)
    (leaves,) = (rule for rule in rules(text) if "up-create-group" in rule)
    assert "(goal gl-begin 1)" in leaves
    assert "(event-detected trigger 12)" in text
    assert "(set-goal gl-camp-x 11)" in text
    scenario, _ = _ended("3")
    told = sending(scenario, 12)
    assert {each.source_player for trigger in told for each in trigger.conditions} == {1}
    assert 109 in {each.object_list for trigger in told for each in trigger.conditions}


def test_the_persians_build_their_wonder_sooner_when_the_one_of_lydia_has_fallen() -> None:
    text = _script("8", 4)
    assert "(event-detected trigger 24)" in text
    (builds,) = (rule for rule in rules(text) if "(build 276)" in rule)
    assert "(goal gl-wonder-told 1)" in builds
    (done,) = (rule for rule in rules(text) if "(up-compare-goal gl-wonders >= 1)" in rule)
    assert "(set-goal gl-wonder-told 0)" in done  # When the player destroys it, no second one comes.
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-8"]["4"]) for level in settings.SHARES]
    assert [each["gl-wonder-wait"] for each in levels] == [270, 180, 135]
    assert [each["gl-wonder-latest"] for each in levels] == [1260, 840, 630]
    assert "(up-modify-goal gl-wonder-at g:= gl-wonder-latest)" in text  # Even when the one before still stands.
    assert "(up-modify-goal gl-wonder-at g:min gl-wonder-sooner)" in text
    scenario, _ = _ended("8")
    triggers = sending(scenario, 24)
    assert [(each.source_player, trigger.enabled) for trigger in triggers for each in trigger.conditions] == [(2, True)]


def test_eber_nari_waits_for_the_wonder_of_the_persians_which_does_not_stand_yet() -> None:
    scenario, _ = _ended("8")
    triggers = scenario.trigger_manager.triggers
    gone, beaten = sending(scenario, 23)
    assert not gone.enabled  # Without a Wonder at the start, that would be true at once.
    (begun,) = (each for each in triggers if any(one.trigger_id == gone.trigger_id for one in each.effects))
    assert [each.source_player for each in begun.conditions] == [4]
    assert [each.source_player for each in beaten.conditions] == [4, 2]  # And Lydia's Wonder is gone.


def test_the_spartans_send_the_camp_that_is_nearest_to_athens_first() -> None:
    (leaves,) = (rule for rule in rules(_script("6", 2)) if "up-create-group" in rule)
    assert leaves.index("up-clean-search 1 ") < leaves.index("up-create-group")
    assert "up-clean-search" not in "".join(rule for rule in rules(_script("5", 2)) if "up-create-group" in rule)


def test_the_thebans_are_an_enemy_who_guards_the_camp() -> None:
    """The owner, 2026-12-27: "theban army is also your ally, which shouldn't happen"."""
    changed = on_top_of(MISSIONS["6"], "glory-of-greece-6")
    assert {changed.players[0].stances[3], changed.players[3].stances[0]} == {ENEMY}
    scenario, _ = _ended("6")
    assert [each.name for each in scenario.trigger_manager.triggers if "ally" in each.name] == []
    assert guards("glory-of-greece-6") == [4]


def test_all_spartans_storm_athens_from_the_first_minute() -> None:
    """The owner, 2026-12-27: "the spartans should attack with all they have forcing you away, but they idle"."""
    scenario, ids = _ended("6")
    storms = [each for each in scenario.trigger_manager.triggers if "storms" in each.name]
    soldiers = {ids[each.id] for each in MISSIONS["6"].players[1].objects if object_name(each.kind) in SOLDIERS}
    assert len(soldiers) == 54
    orders = [one for each in storms for one in each.effects if one.selected_object_ids]
    assert len(orders) == 2
    assert all(set(one.selected_object_ids) == soldiers for one in orders)
    assert [each.conditions[0].timer for each in storms] == [60, 210, 60]
    assert [bool(each.looping) for each in storms] == [False, False, True]
    assert [bool(each.enabled) for each in storms] == [True, True, False]
    assert [one.trigger_id for one in storms[1].effects] == [storms[2].trigger_id]


def test_no_wave_marches_for_a_tile_under_a_building() -> None:
    """The goal of the Spartans was the tile of the Government Center."""
    text = _script("6", 2)
    (x,), (y,) = (_values(text, f"gl-camp-{axis}") for axis in "xy")
    original = MISSIONS["6"]
    things = [(thing.kind, thing.x, thing.y) for player in original.players for thing in player.objects]
    parts = pieces(Ground("original", original.width, original.terrain, things), "foot")
    soldier = original.players[1].objects[0]
    assert parts[y * original.width + x] == parts[int(soldier.y) * original.width + int(soldier.x)]
    assert max(abs(x - camp(original)[0]), abs(y - camp(original)[1])) <= 8


def test_the_storm_goes_where_a_man_can_walk() -> None:
    plan = storm("glory-of-greece-6")
    assert plan is not None
    original = MISSIONS["6"]
    things = [(thing.kind, thing.x, thing.y) for player in original.players for thing in player.objects]
    parts = pieces(Ground("original", original.width, original.terrain, things), "foot")
    camp = original.players[1].objects
    home = {parts[int(each.y) * original.width + int(each.x)] for each in camp if object_name(each.kind) == "Phalanx"}
    assert {parts[y * original.width + x] for x, y in (plan["fields"], plan["city"])} == home


def test_tiryns_helps_as_far_as_its_houses_at_the_ruins() -> None:
    assert "(set-strategic-number sn-enemy-sighted-response-distance 40)" in _script("2", 2)


def test_the_spartan_navy_trains_triremes() -> None:
    """The suite saw it on 2026-12-27 (tries.md, row 29, on the branch 4070-mixed).

    By its own id none came in 5 minutes. Asked for the Scout Ship, the Dock built a Trireme.
    """
    assert "(train 539)" in _script("6", 3)
    assert "(train 442)" not in _script("6", 3)


def test_the_pirates_look_for_boats_and_never_leave_by_land() -> None:
    (leaves,) = (rule for rule in rules(_script("5", 3)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\S+)", leaves) == ["922"]
