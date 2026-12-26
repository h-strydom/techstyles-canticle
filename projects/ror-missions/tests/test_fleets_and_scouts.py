"""Reads the scripts of Ascent of Egypt: ships, a scout, a race for food, a war that begins later, and who stays."""

import re
from dataclasses import replace

import pytest

from ror_missions import settings
from ror_missions.comfort import Comfort
from ror_missions.conversion import switched
from ror_missions.cursor import UnreadableError
from ror_missions.ending import STAND_GROUND, end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.landing import Landing, by_sea
from ror_missions.layout import laid_out, short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.scouting import way
from ror_missions.settings import numbers
from ror_missions.shores import shore

CAMPAIGN = "ascent-of-egypt"
MISSIONS = {
    short_name(mission).removeprefix(f"{CAMPAIGN}-"): load(mission)
    for mission in all_missions(KEPT)
    if short_name(mission).startswith(CAMPAIGN)
}


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], f"{CAMPAIGN}-{mission}", number)


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def _values(text: str, goal: str) -> list[int]:
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


def test_missions_without_an_opponent_have_no_settings() -> None:
    """The first, the second and the fourth have nobody else. In the fifth the Raiders only stand."""
    named = {mission.rpartition("-")[2] for mission in settings.all_settings() if mission.startswith(CAMPAIGN)}
    assert set(MISSIONS) - named == {"1", "2", "4", "5"}
    assert [len(MISSIONS[number].players) for number in ("1", "2", "4", "5")] == [1, 1, 1, 2]


def test_the_raiders_stand_and_nobody_else_does() -> None:
    for number, original in MISSIONS.items():
        mission = f"{CAMPAIGN}-{number}"
        scenario, ids = laid_out(original, mission)
        end(scenario, original, ids, mission, Comfort())
        orders = [each for each in scenario.trigger_manager.triggers if each.name.endswith("stands still")]
        assert len(orders) == (number == "5")
        for order in orders:
            (effect,) = order.effects
            assert effect.attack_stance == STAND_GROUND
            assert len(effect.selected_object_ids) == 6


def test_the_scout_goes_to_the_nearest_discovery_first_and_to_all() -> None:
    original = MISSIONS["3"]
    stops = way(original, original.players[1])
    assert stops[0] == (9, 34)
    there = {(int(thing.x), int(thing.y)) for thing in original.neutral if object_name(thing.kind) == "Discovery"}
    assert set(stops) == there
    assert len(stops) == 5
    text = _script("3", 2)
    assert _values(text, "gl-scout-waits") == [180, 90, 0]
    assert _values(text, "gl-stop-x") == [x for x, _ in stops]


def test_a_script_leads_one_scout_and_no_more() -> None:
    original = MISSIONS["3"]
    with pytest.raises(UnreadableError, match="has 0 scouts"):
        _ = way(original, original.players[0])


def test_lower_egypt_saves_its_food_for_the_race() -> None:
    """The longer the race, the more it keeps, until it has the 2000 of its goal."""
    text = _script("6", 2)
    saved = [rule for rule in _rules(text) if "food-amount <" in rule]
    amounts = [int(found[1]) for rule in saved for found in re.finditer(r"food-amount < (\d+)", rule)]
    assert amounts == [250 * step for step in range(1, 9)]
    assert all("(set-goal gl-saving 1)" in rule and "(set-goal gl-holding 1)" in rule for rule in saved)
    starts, steps = _values(text, "gl-keeps-from"), _values(text, "gl-keeps-step")
    ends = [round((first + 7 * step) / 60) for first, step in zip(starts, steps, strict=True)]
    assert ends == [60, 40, 30]
    assert [round(each / 60) for each in _values(text, "gl-keeps-end")] == ends


def test_lower_egypt_is_not_done_before_its_time() -> None:
    """With an eighth missing nobody gathers food any more, until the last minute has come."""
    rules = _rules(_script("6", 2))
    (brake,) = (rule for rule in rules if "sn-food-gatherer-percentage 0)" in rule)
    assert "(up-compare-goal gl-time g:< gl-keeps-end)" in brake
    assert "(food-amount >= 1750)" in brake
    before = rules[rules.index(brake) - 1]
    assert "sn-food-gatherer-percentage 60)" in before
    assert "disable-self" not in before


def test_an_attack_does_not_make_lower_egypt_spend_its_food() -> None:
    (trains,) = (rule for rule in _rules(_script("6", 2)) if "(train 281)" in rule)
    assert "(goal gl-holding 0)" in trains
    assert "(or (goal gl-holding 0) (town-under-attack))" not in trains


def test_the_canaanites_begin_the_war_before_their_first_wave_leaves() -> None:
    (war,) = (rule for rule in _rules(_script("7", 3)) if "gl-time g:>= gl-war" in rule)
    assert "(set-signal 3)" in war
    assert "(up-modify-goal gl-war c:- 60)" in _script("7", 3)
    assert "gl-war" not in _script("7", 4)
    assert min(_values(_script("7", 3), "gl-first")) - 60 >= 15 * 60  # Never before the first quarter of an hour.


def test_the_stone_thrower_stays_at_home_in_the_first_attack() -> None:
    text = _script("8", 2)
    assert _values(text, "gl-siege") == [0, 0, 0]
    assert _values(text, "gl-siege-later") == [1, 1, 1]
    rules = _rules(text)
    leaves = next(place for place, rule in enumerate(rules) if "up-create-group" in rule)
    later = next(place for place, rule in enumerate(rules) if "(up-modify-goal gl-siege g:= gl-siege-later)" in rule)
    assert later == leaves + 1  # The next part takes the sign away that a wave has left.
    assert min(_values(text, "gl-smallest")) > 1  # It never goes alone.


def test_ships_leave_and_the_soldiers_stay() -> None:
    for mission, number in (("7", 4), ("9", 2), ("10", 2), ("11", 2)):
        (leaves,) = (rule for rule in _rules(_script(mission, number)) if "up-create-group" in rule)
        assert re.findall(r"up-find-local c: (\S+)", leaves) == ["922"]


def test_ships_go_to_water_near_the_dock_of_the_person() -> None:
    def far(mission: str, number: int) -> float:
        original = MISSIONS[mission]
        x, y = shore(original, original.players[number - 1])
        docks = [thing for thing in original.players[0].objects if object_name(thing.kind) == "Dock"]
        return max(abs(docks[0].x - x), abs(docks[0].y - y))

    assert far("7", 4) <= 4
    assert far("10", 2) <= 4
    assert far("11", 2) <= 4


def test_a_player_without_a_ship_has_no_water() -> None:
    original = MISSIONS["8"]
    with pytest.raises(UnreadableError, match="no ship and no Dock"):
        _ = shore(original, original.players[1])


def test_the_outposts_of_canaan_never_leave() -> None:
    original, text = MISSIONS["12"], _script("12", 2)
    (leaves,) = (rule for rule in _rules(text) if "up-create-group" in rule)
    assert "(up-filter-distance c: -1 c: 25)" in leaves
    assert "(set-strategic-number sn-enemy-sighted-response-distance 12)" in text
    (home,) = (thing for thing in original.players[1].objects if object_name(thing.kind) == "Town Center")
    soldiers = [thing for thing in original.players[1].objects if object_name(thing.kind) in {"Bowman", "Clubman"}]
    near = [thing for thing in soldiers if (thing.x - home.x) ** 2 + (thing.y - home.y) ** 2 <= 25**2]
    assert len(near) >= 12 + settings.all_settings()["ascent-of-egypt-12"]["2"].get("guards", 0)
    assert len(soldiers) - len(near) >= 16


def test_one_change_reaches_every_opponent_on_every_level(monkeypatch: pytest.MonkeyPatch) -> None:
    """Also those who have numbers of their own for a level."""
    everybody = [his for mission in settings.all_settings().values() for his in mission.values() if "attack" in his]
    before = [numbers(level, his) for his in everybody for level in settings.SHARES]
    monkeypatch.setattr(settings, "PRESSURE", replace(settings.PRESSURE, minutes=2, size=2))
    after = [numbers(level, his) for his in everybody for level in settings.SHARES]
    for one, other in zip(before, after, strict=True):
        assert other["gl-first"] == pytest.approx(2 * one["gl-first"], abs=1)
        assert other["gl-pause"] == pytest.approx(2 * one["gl-pause"], abs=1)
        if one["gl-smallest"] > 1 or one["gl-largest"] < settings.EVERYBODY:
            assert other["gl-largest"] == 2 * one["gl-largest"]


def test_a_landing_has_places_of_its_own_in_the_script() -> None:
    """It stands beside the waves of ships, so no number may mean two things."""
    text = f"{_script('10', 2)}\n{by_sea(Landing((10, 20), (5, 6), first=600, pause=300))}"
    goals = {found[1]: int(found[2]) for found in re.finditer(r"\(defconst (gl-\S+) (\d+)\)", text)}
    single = [number for name, number in goals.items() if not name.endswith("-y")]
    assert len(single) == len(set(single))
    places = {number + 1 for name, number in goals.items() if name.endswith("-x")}
    assert not places & set(single)
    assert "(set-goal gl-beach-x 10)" in text
    assert "(up-target-point gl-beach-x 9 -1 -1)" in text


def test_a_group_takes_its_size_from_a_goal_with_a_low_number() -> None:
    """In the game no group came with goal 103, and one came with 3 and with 37."""
    ways = [by_sea(Landing((10, 20), (5, 6), first=600, pause=300)), _script("10", 2)]
    for text in ways:
        goals = {found[1]: int(found[2]) for found in re.finditer(r"\(defconst (gl-\S+) (\d+)\)", text)}
        sizes = [found[1] for found in re.finditer(r"\(up-create-group 0 (\S+) ", text)]
        assert sizes
        assert all(goals[size] < 41 for size in sizes)


def test_the_script_looks_at_a_group_only_when_it_runs_again() -> None:
    """The game counts a new group in the next run, so whoever asks for it stands in front of the one who makes it."""
    text = by_sea(Landing((10, 20), (5, 6), first=600, pause=300))
    assert text.index("(up-group-size c: landing > 0)") < text.index("(up-create-group 0 ")
    assert text.count("(up-group-size") == 1


def test_nobody_lands_before_the_game_has_shown_it() -> None:
    for number, original in MISSIONS.items():
        for player in original.players[1:]:
            assert "gl-landing-step" not in _script(number, player.number)


def test_the_docks_that_ships_look_for_are_all_forms_of_it() -> None:
    aims = "".join(rule for rule in _rules(_script("10", 2)) if "up-find-remote" in rule)
    assert all(f"up-find-remote c: {form} " in aims for form in switched(("Dock",), "buildings"))
