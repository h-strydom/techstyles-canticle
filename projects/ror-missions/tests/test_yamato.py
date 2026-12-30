"""Reads the scripts and triggers of Yamato: the tribute of the Soga, the two foes of the Emperor, and who stays."""

import itertools
import re
from functools import cache
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import objectives, settings
from ror_missions.comfort import switched_on
from ror_missions.converted import converted
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import diplomacy_hint, laid_out, short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.reach import Ground, pieces
from scenarios.library import Scenario, Trigger

CAMPAIGN = "yamato"
ALL = {short_name(mission): mission for mission in all_missions(KEPT)}
MISSIONS = {str(number): load(ALL[f"{CAMPAIGN}-{number}"]) for number in range(1, 9)}
ENEMY = 3


def _script(mission: str, number: int) -> str:
    name = f"{CAMPAIGN}-{mission}"
    return script_for(load(ALL[name]), name, number)


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def _leaves(mission: str, number: int) -> str:
    (rule,) = (each for each in _rules(_script(mission, number)) if "up-create-group 0 0 c: wave" in each)
    return rule


@cache
def _ended(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    name = f"{CAMPAIGN}-{mission}"
    original = wanted(MISSIONS[mission], name, switched_on())
    scenario, ids = laid_out(original, name)
    _ = end(scenario, original, ids, name, switched_on())
    return scenario, ids, scenario.trigger_manager.triggers


@pytest.mark.parametrize("number", MISSIONS)
def test_every_mission_converts_with_its_limits(number: str, tmp_path: Path) -> None:
    """The build refuses a player who can reach what the original forbids him."""
    assert converted(ALL[f"{CAMPAIGN}-{number}"], tmp_path, switched_on(), {})


def test_everybody_with_a_wish_has_settings() -> None:
    """Who only stands guard, and the peaceful villages, have none."""
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"2": [2], "4": [2, 3, 4], "5": [2], "6": [2, 3], "7": [2, 3], "8": [2]}


@pytest.mark.parametrize(("mission", "number"), [("1", 3), ("2", 2), ("3", 3), ("5", 2)])
def test_guards_stand_at_their_places(mission: str, number: int) -> None:
    _, ids, triggers = _ended(mission)
    (order,) = (each for each in triggers if each.name.endswith("stands guard"))
    (effect,) = order.effects
    assert sorted(effect.selected_object_ids) == sorted(
        ids[thing.id] for thing in MISSIONS[mission].players[number - 1].objects
    )


def test_the_neighbours_of_a_post_in_the_canyon_come_on_hard_alone() -> None:
    """The distance to help did not move his guards (test_neighbours.py), so on Hard the script orders them."""
    text = _script("5", 2)
    orders = [rule for rule in _rules(text) if "gl-call-x 19" in rule]
    assert orders
    assert all("difficulty <= 1" in rule for rule in orders)
    assert all("difficulty <= 1" in rule for rule in _rules(text) if "up-create-group" in rule)


def test_shikoku_trains_nothing_and_sends_the_ships_it_has() -> None:
    assert "(train " not in _script("2", 2)
    assert "(up-find-local c: 922" in _leaves("2", 2)


def test_the_brown_kibi_come_by_water_alone() -> None:
    picks = [rule for rule in _rules(_script("4", 4)) if "up-create-group 0 0 c: wave" in rule]
    assert picks  # Each wave, and his last attack (gives_up.py).
    assert all(re.findall(r"up-find-local c: (\S+)", rule) == ["922"] for rule in picks)


def test_the_emperor_goes_for_asuka_until_he_has_seen_the_person() -> None:
    rules = _rules(_script("7", 2))
    (there,) = (each for each in rules if "sn-focus-player-number 3" in each and "gl-turn" not in each)
    assert "(goal gl-found-you 0)" in there
    (seen,) = (each for each in rules if "(set-goal gl-found-you 1)" in each and "gl-found-others" in each)
    assert "(up-compare-goal gl-found-others > 0)" in seen
    assert "(set-goal gl-camp-x 60)" in "".join(rules)  # Beside the Government Center of Asuka.
    assert "(set-goal gl-camp-x 60)" not in seen
    assert rules.index(seen) < rules.index(there) < rules.index(_leaves("7", 2)[:])
    others = _script("6", 2)
    assert "gl-found-you" not in others


def test_the_soga_wait_for_the_war_and_count_their_minute_from_it() -> None:
    assert "(goal gl-begin 1)" in _leaves("6", 2)
    (begins,) = (rule for rule in _rules(_script("6", 2)) if "(set-goal gl-begin 1)" in rule)
    assert "(up-modify-goal gl-next-wave g:+ gl-first)" in begins
    assert "(up-modify-goal gl-late g:+ gl-pause)" in begins


def test_the_soga_ask_again_and_again_and_one_miss_is_war() -> None:
    _, _, triggers = _ended("6")
    (told,) = (each for each in triggers if any(effect.ai_script_goal == 32 for effect in each.effects))
    assert told.name == "player 2 hears that you are at war"
    missed = [each for each in triggers if each.name.startswith("tribute ")]
    paid = [
        (condition.quantity, condition.attribute, condition.source_player, condition.inverted)
        for trigger in missed[:3]
        for condition in trigger.conditions
        if condition.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE
    ]
    assert paid == [(200, 452, 1, 1), (400, 452, 1, 1), (600, 452, 1, 1)]
    times = [[c.timer for c in t.conditions if c.condition_type == ConditionId.TIMER] for t in missed[:2]]
    assert times == [[210], [390]]
    (war,) = (each for each in triggers if each.name.startswith("you are no ally of Soga"))
    stances = {
        (effect.source_player, effect.target_player)
        for effect in war.effects
        if effect.effect_type == EffectId.CHANGE_DIPLOMACY and effect.diplomacy == ENEMY
    }
    assert stances == {(1, 2), (2, 1), (2, 3), (3, 2)}
    off = {effect.trigger_id for effect in war.effects if effect.effect_type == EffectId.DEACTIVATE_TRIGGER}
    assert {each.trigger_id for each in missed} <= off
    assert "Soga" in diplomacy_hint(MISSIONS["6"], "yamato-6")


def test_the_revolt_builds_again_what_it_loses_and_no_wonder() -> None:
    text = _script("8", 2)
    built = re.findall(r"\(build (\d+)\)", text)
    assert {"12", "87", "101", "49", "109"} <= set(built)
    assert "45" not in built  # It may not build a Dock.
    assert "276" not in built


def test_the_temple_of_the_izumo_keeps_its_soldiers() -> None:
    text = _script("4", 2)
    assert "(up-filter-distance c: -1 c: 30)" in text
    temple = [t for t in MISSIONS["4"].players[1].objects if t.x > 100 and t.y < 40 and object_name(t.kind) == "Temple"]
    assert temple


def test_the_izumo_go_for_nothing_beyond_the_cliffs() -> None:
    """Cliffs part their land from the start of the person, and a wave that marches there stands at them for ever."""
    original = MISSIONS["4"]
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    standing = [(thing.kind, thing.x, thing.y) for thing in things]
    size = original.width
    land = pieces(Ground("original", size, original.terrain, standing), "foot")
    his, yours = land[87 * size + 56], land[14 * size + 25]
    assert his != yours
    away = settings.all_settings()["yamato-4"]["2"].get("attack", {}).get("avoids", [0, 0, 0])
    near = {
        land[y * size + x]
        for y in range(size)
        for x in range(size)
        if (x - away[0]) ** 2 + (y - away[1]) ** 2 < away[2] ** 2
    }
    assert yours in near
    assert his not in near
    # A wave that stands, fights at a wall or makes a last attack looks around itself, and marches nowhere by that.
    looks = ("gl-stuck", "gl-breach", "gl-quit")
    seen = [r for r in _rules(_script("4", 2)) if "up-find-remote c: 904" in r and not any(each in r for each in looks)]
    assert len(seen) == 2  # Whether he leaves, and where to.
    assert all("up-remove-objects 2 44 < 35" in rule for rule in seen)


def test_nobody_comes_to_the_mountain_temple_before_you_can_build_a_defence() -> None:
    """Three attacks came before minute 5 on Hard, and the player starts with three villagers (4384)."""
    his = settings.all_settings()["yamato-4"]
    yellow, brown = (settings.numbers("hard", his[number]) for number in ("3", "4"))
    times = (yellow["gl-first"], brown["gl-first"], brown["gl-landing-starts"])
    assert min(times) >= 7 * settings.MINUTE
    assert all(later - sooner >= settings.MINUTE for sooner, later in itertools.pairwise(times))


def test_the_brown_kibi_land_beside_your_camp() -> None:
    text = _script("4", 4)
    assert "gl-beach-x" in text
    assert "(goal gl-landing-waits 0)" not in text


def test_the_soga_follow_you_over_the_water_once_you_have_moved() -> None:
    text = _script("6", 2)
    assert "(defconst gl-landing-waits 130)" in text
    assert "(set-goal gl-landing-waits 2)" in text
    for number in (32, 42):
        assert f"(event-detected trigger {number})" in text
    _, _, triggers = _ended("6")
    told = [each for each in triggers if each.name.startswith("player 2 hears that you have moved")]
    assert told
    assert all([effect.ai_script_goal for effect in each.effects] == [42] for each in told)


def _his(mission: str, number: int) -> settings.Settings:
    return settings.all_settings()[f"{CAMPAIGN}-{mission}"][str(number)]


# The buildings that train each kind.
MADE_IN = {
    "Barracks": {"Clubman", "Broad Swordsman"},
    "Archery Range": {"Bowman", "Composite Bowman", "Horse Archer", "Chariot Archer"},
    "Stable": {"Cavalry"},
    "Siege Workshop": {"Stone Thrower"},
    "Dock": {"Scout Ship", "Light Transport"},
}


@pytest.mark.parametrize(("mission", "number"), [("4", 4), ("6", 2), ("7", 2), ("8", 2)])
def test_an_enemy_with_a_town_builds_again_what_trains_his_men(mission: str, number: int) -> None:
    """A general opponent rebuilds what it loses (rules/README.md). The Kibi may not build a Stable."""
    his = _his(mission, number)
    builds = set(his.get("town", {}).get("builds", {}))
    needed = {building for building, kinds in MADE_IN.items() if kinds & set(his.get("trains", {}))}
    if (mission, number) == ("8", 2):
        needed -= {"Dock"}  # He may not build one.
    assert needed <= builds


def test_the_emperor_finds_you_in_the_end_although_his_riders_never_pass() -> None:
    """His waves ride to Asuka, more than 100 tiles from your town, so he saw nothing of yours and never came."""
    rules = _rules(_script("7", 2))
    (found,) = (rule for rule in rules if "g:>= gl-finds-at" in rule)
    assert "(goal gl-found-you 0)" in found
    assert "(set-goal gl-found-you 1)" in found
    assert "(set-strategic-number sn-focus-player-number 1)" in found
    assert "(set-goal gl-camp-x 60)" not in found
    levels = [settings.numbers(level, _his("7", 2))["gl-finds-at"] for level in settings.SHARES]
    assert levels == [1080, 720, 540]


def test_the_soga_cross_the_water_with_warships_beside_their_transport() -> None:
    """The guides see them follow you with Triremes, and they trained no warship at all."""
    text = _script("6", 2)
    ships = [rule for rule in _rules(text) if "(train 539)" in rule]
    assert ships
    assert all("(wood-amount >= 300)" in rule for rule in ships)
    assert "up-find-local c: 922 c: 10" in text


def test_the_revolt_counts_the_kinds_of_buildings_that_are_gone() -> None:
    goal = next(iter(objectives.table()["yamato-8"]["goals"]))
    assert goal.get("count") == ["Revolt buildings destroyed"]
    says = goal.get("says", "").format("<x>/6")
    assert says.startswith("<x>/6")
    for name in ("Town Center", "Barracks", "Archery Range", "Stable", "Siege Workshop", "Dock"):
        assert name in goal.get("full", "")


def test_every_third_wave_of_the_emperor_goes_to_asuka_again() -> None:
    """After minute 12 no wave aimed at the Government Center of Asuka, so to keep it was no goal any more."""
    rules = _rules(_script("7", 2))
    (counted,) = (rule for rule in rules if "(up-modify-goal gl-turn c:+ 1)" in rule)
    assert "(goal gl-found-you 1)" in counted
    assert "(goal gl-left 1)" in counted
    (third,) = (rule for rule in rules if "(up-compare-goal gl-turn >= 3)" in rule)
    assert "(set-strategic-number sn-focus-player-number 3)" in third
    assert "(set-goal gl-camp-x 60)" in third
    assert "(set-goal gl-turn 0)" in third
    (others,) = (rule for rule in rules if "(up-compare-goal gl-turn < 3)" in rule)
    assert "(set-strategic-number sn-focus-player-number 1)" in others
    assert "(set-goal gl-camp-x 60)" not in others
    assert rules.index(counted) < rules.index(third)


def test_the_brown_kibi_keep_the_wood_of_their_transport() -> None:
    ships = [rule for rule in _rules(_script("4", 4)) if "(train 539)" in rule]
    assert ships
    assert all("(wood-amount >= 300)" in rule for rule in ships)


def test_the_turns_of_the_waves_leave_the_goals_of_a_search_state_alone() -> None:
    """The mixed waves keep a search state in the four goals from 140, and counted the turns over it."""
    goals = {int(str(found[1])) for found in re.finditer(r"\(defconst gl-turn(?:ed)? (\d+)\)", _script("7", 2))}
    assert goals
    assert not goals & set(range(140, 144))
