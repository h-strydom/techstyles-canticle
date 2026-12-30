"""Reads the scripts of Ascent of Egypt: ships, a race for food, a war that begins later, who stays, and the scout."""

import math
import re
from dataclasses import replace
from pathlib import Path

import pytest
from mission_reading import campaign_missions, picking, rules

import ror_missions
from ror_missions import settings
from ror_missions.comfort import Comfort
from ror_missions.conversion import switched
from ror_missions.cursor import UnreadableError
from ror_missions.ending import end
from ror_missions.landing import Landing, by_sea
from ror_missions.layout import laid_out
from ror_missions.names import object_name
from ror_missions.opponents import general, script_for
from ror_missions.scouting import way
from ror_missions.settings import Scouting, Settings, numbers
from ror_missions.shores import shore
from ror_missions.sources import TRAIN_TIME
from ror_missions.stances import DEFENSIVE, STAND_GROUND
from ror_missions.waves import Leader
from scenarios.library import Scenario

CAMPAIGN = "ascent-of-egypt"
MISSIONS = campaign_missions(CAMPAIGN)


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], f"{CAMPAIGN}-{mission}", number)


def _values(text: str, goal: str) -> list[int]:
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


def test_missions_without_an_opponent_have_no_settings() -> None:
    """The first, the second and the fourth have nobody else. The Libyans and the Raiders of 3 and 5 only guard."""
    named = {mission.rpartition("-")[2] for mission in settings.all_settings() if mission.startswith(CAMPAIGN)}
    assert set(MISSIONS) - named == {"1", "2", "3", "4", "5"}
    assert [len(MISSIONS[number].players) for number in ("1", "2", "4", "5")] == [1, 1, 1, 2]


def _ending(number: str) -> tuple[Scenario, dict[int, int]]:
    original, mission = MISSIONS[number], f"{CAMPAIGN}-{number}"
    scenario, ids = laid_out(original, mission)
    _ = end(scenario, original, ids, mission, Comfort())
    return scenario, ids


def test_the_libyans_of_the_discoveries_only_guard() -> None:
    """Nobody sends a scout. They stand where they are, and come back after a short chase."""
    scenario, ids = _ending("3")
    (order,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("stands guard"))
    (effect,) = order.effects
    assert effect.attack_stance == DEFENSIVE
    assert sorted(effect.selected_object_ids) == sorted(ids[thing.id] for thing in MISSIONS["3"].players[1].objects)
    assert "up-target-point" not in _script("3", 2)
    assert "attack-groups 0" in _script("3", 2)


def test_the_river_outpost_is_not_won_by_destroying_the_nubians() -> None:
    """The file counts it. The owner does not, because they have next to nothing."""
    scenario, _ = _ending("9")
    wins = [each.name for each in scenario.trigger_manager.triggers if " wins: " in each.name]
    assert wins
    assert not [name for name in wins if "is defeated" in name]


def test_no_soldier_in_egypt_has_the_order_to_stand_still() -> None:
    """The Raiders of Skirmish had it. The owner, who played it: they "shouldn't be on standground" (2026-12-27)."""
    for number in MISSIONS:
        scenario, _ = _ending(number)
        orders = [each for each in scenario.trigger_manager.triggers if "holds back a Stone Thrower" not in each.name]
        effects = [effect for each in orders for effect in each.effects]
        assert not [each for each in effects if each.attack_stance == STAND_GROUND]


def test_the_scout_goes_to_the_nearest_discovery_first_and_to_all() -> None:
    original = MISSIONS["3"]
    stops = way(original, original.players[1])
    assert stops[0] == (9, 34)
    there = {(int(thing.x), int(thing.y)) for thing in original.neutral if object_name(thing.kind) == "Discovery"}
    assert set(stops) == there
    assert len(stops) == 5
    waits = {"standard": 3, "moderate": 1.5, "hard": 0}
    paces = {level: Scouting(first=4, waits=minutes) for level, minutes in waits.items()}
    text = general(Settings(scouts=paces), Leader(2), stops)
    assert _values(text, "gl-scout-waits") == [180, 90, 0]
    assert _values(text, "gl-stop-x") == [x for x, _ in stops]


def test_a_script_leads_one_scout_and_no_more() -> None:
    original = MISSIONS["3"]
    with pytest.raises(UnreadableError, match="has 0 scouts"):
        _ = way(original, original.players[0])


def test_the_canaanites_attack_at_their_minute_with_no_war_to_begin() -> None:
    """The owner, 2026-12-29: "make them enemies here as well". On Hard they press no sooner than before."""
    text = _script("7", 3)
    assert "gl-war" not in text
    assert sorted(set(_values(text, "gl-first"))) == [16 * 60, 20 * 60, 30 * 60]


def test_siege_weapons_that_wait_stay_at_home_in_the_first_attack() -> None:
    text = script_for(campaign_missions("the-first-punic-war")["1"], "the-first-punic-war-1", 3)
    assert _values(text, "gl-siege") == [0, 0, 0]
    assert min(_values(text, "gl-siege-later")) >= 1
    listed = rules(text)
    leaves = next(place for place, rule in enumerate(listed) if "up-create-group 0 0 c: wave" in rule)
    later = next(place for place, rule in enumerate(listed) if "(up-modify-goal gl-siege g:= gl-siege-later)" in rule)
    assert later == leaves + 1  # The next part takes the sign away that a wave has left.
    assert min(_values(text, "gl-smallest")) > 1  # It never goes alone.


def test_ships_leave_and_the_soldiers_stay() -> None:
    for mission, number in (("7", 4), ("9", 2), ("10", 2), ("11", 2)):
        (leaves,) = (rule for rule in rules(_script(mission, number)) if "up-create-group 0 0 c: wave" in rule)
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


def test_a_player_without_a_ship_or_a_town_has_no_water() -> None:
    """A town without a ship builds its Dock on the water beside it. Who has no town either has no water of his own."""
    original = MISSIONS["3"]
    with pytest.raises(UnreadableError, match="no ship and no Dock"):
        _ = shore(original, original.players[1])


def test_the_outposts_of_canaan_never_leave() -> None:
    original, text = MISSIONS["12"], _script("12", 2)
    searches = picking(text).split("(up-full-reset-search)")[1:]
    assert searches
    assert all("(up-filter-distance c: -1 c: 42)" in search.partition("(up-find-local ")[0] for search in searches)
    around = settings.all_settings()["ascent-of-egypt-12"]["2"].get("attack", {}).get("around", [0, 0])
    assert "(set-strategic-number sn-enemy-sighted-response-distance 12)" in text
    soldiers = [thing for thing in original.players[1].objects if object_name(thing.kind) in {"Bowman", "Clubman"}]
    near = [thing for thing in soldiers if math.dist((thing.x, thing.y), around) <= 42]
    # A soldier of an outpost helps within 12 tiles. So no building or post lies near the edge.
    assert min(math.dist((thing.x, thing.y), around) for thing in soldiers if thing not in near) > 42 + 3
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


def test_a_list_is_cut_to_its_size_before_it_becomes_a_group() -> None:
    """The game takes the number of a goal as the count of a group, and not what stands in the goal.

    The goal of the landing has the number 3, so three went aboard and not five. A 0 takes all that are left.
    """
    landing = by_sea(Landing((10, 20), (5, 6), first=600, pause=300))
    for text, size in ((landing, "gl-landing-size"), (_script("10", 2), "gl-wave-size")):
        groups = [found[1] for found in re.finditer(r"\(up-create-group (\S+ \S+) ", text)]
        assert groups
        assert set(groups) == {"0 0"}
        # The old group may be dissolved in between: that does not touch the list that was found.
        dissolved = r"(?:\(up-(?:modify-group-flag 0|reset-group) c: \w+\)\s+)*"
        assert re.search(rf"\(up-remove-objects 1 -1 g:>= {size}\)\s+{dissolved}\(up-create-group 0 0 ", text)


def test_no_script_of_ours_gives_a_group_its_count() -> None:
    """Finding F-0046: the game would take the number of the goal. Our scripts are files and lines in Python."""
    source = Path(ror_missions.__file__).parent
    asked = {
        (path.name, str(found[1]))
        for path in source.rglob("*")
        if path.suffix in {".per", ".py"}
        for found in re.finditer(r"up-create-group (\S+ \S+)", path.read_text(encoding="utf-8"))
    }
    # The files are named, not counted, so that two branches which each add a group do not collide on a number.
    places = {"fleet.py", "landing.per", "landing.py", "mark.per", "mark.py", "neighbours.py", "waves.py"}
    assert {name for name, _ in asked} >= places
    assert {found for _, found in asked} == {"0 0"}


def test_a_wave_is_cut_to_its_size_only_when_all_who_stay_are_left_out() -> None:
    """A search for 4 found the 4 who were ashore already. They were left out, and nobody left on foot."""
    wave = _script("10", 2).partition("(up-create-group 0 0 c: wave)")[0].rpartition("(up-full-reset-search)")[2]
    assert "(up-remove-objects 1 -1 " in wave
    assert "g: gl-wave-size" not in wave.partition("(up-remove-objects 1 -1 ")[0]


def test_the_script_looks_at_a_group_only_when_it_runs_again() -> None:
    """The game counts a new group in the next run, so whoever asks for it stands in front of the one who makes it."""
    text = by_sea(Landing((10, 20), (5, 6), first=600, pause=300))
    made = text.index("(up-create-group 0 0 c: landing)")
    assert "(up-group-size c: landing > 0)" in text[:made]
    assert "(up-group-size c: landing" not in text[made:]


def test_soldiers_land_only_where_the_owner_saw_them_come_ashore() -> None:
    landing = {
        (number, player.number)
        for number, original in MISSIONS.items()
        for player in original.players[1:]
        if "gl-landing-step" in _script(number, player.number)
    }
    assert landing == {("10", 2), ("11", 2)}


def test_the_docks_that_ships_look_for_are_all_forms_of_it() -> None:
    aims = "".join(rule for rule in rules(_script("10", 2)) if "up-find-remote" in rule)
    assert all(f"up-find-remote c: {form} " in aims for form in switched(("Dock",), "buildings"))


def test_the_stone_thrower_of_religion_is_held_back() -> None:
    """The owner, 2026-12-27: "hold the stone thrower back, otherwise after the first attack it gets given over"."""
    scenario, _ = _ending("8")
    (order,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("holds back a Stone Thrower"))
    (effect,) = order.effects
    assert (effect.attack_stance, effect.source_player) == (STAND_GROUND, 2)
    (held,) = effect.selected_object_ids
    (thrower,) = (unit for player in scenario.unit_manager.units for unit in player if unit.reference_id == held)
    assert (int(thrower.x), int(thrower.y), thrower.player) == (14, 36, 2)
    script = script_for(MISSIONS["8"], "ascent-of-egypt-8", 2)
    assert "siege-weapon-class" not in script


def test_your_wonder_goes_up_fast_in_the_mission_about_it_and_nowhere_else() -> None:
    """The owner, 2026-12-27: they "made the wonder, only on this missions, build a lot faster"."""
    fast = {
        number: [
            (effect.object_list_unit_id, effect.source_player, effect.quantity)
            for each in _ending(number)[0].trigger_manager.triggers
            for effect in each.effects
            if effect.object_attributes == TRAIN_TIME
        ]
        for number in MISSIONS
    }
    assert {number: found for number, found in fast.items() if found} == {"11": [(276, 1, 875)]}
