"""Builds the maps of the suite, reads them back, and plays their triggers with a small stand-in for the game."""

import re
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.command import main
from ror_missions.our_scripts import script
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import ENEMY, FOE, FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.maps import DEEP_WATER, WATER, built, planned
from ror_missions.suite.seen import destroyed, owns
from scenarios.library import Scenario, Trigger, opened

SCRIPTS = (
    *("breaker", "cutters", "miners", "foragers", "empty", "finder", "founder", "harasser", "lander", "ferry"),
    *("level", "limited", "payer", "quitter", "still", "town", "workers"),
)
MAPS = planned(ENTRIES)
SOLDIER = 281
NO_AI = 2


each_map = pytest.mark.parametrize("number", range(len(MAPS)))


@cache
def _scenario(number: int) -> Scenario:
    return built(MAPS[number]).scenario


# The whole suite


@each_map
def test_every_trigger_points_at_something_that_exists(number: int) -> None:
    scenario = _scenario(number)
    triggers = scenario.trigger_manager.triggers
    known = {trigger.trigger_id for trigger in triggers}
    things = {unit.reference_id for units in scenario.unit_manager.units for unit in units}
    size = scenario.map_manager.map_size
    for trigger in triggers:
        assert trigger.conditions
        for condition in trigger.conditions:
            assert condition.unit_object in {None, -1} | things
        for effect in trigger.effects:
            assert effect.trigger_id in {None, -1} | known
            assert set(effect.selected_object_ids or []) <= things
            assert effect.location_object_reference in {None, -1} | things
            assert (effect.location_x or 0) < size


@each_map
def test_no_cell_touches_another(number: int) -> None:
    """Whatever walks or shoots stays in its cell, because deep water lies around it that is wider than any range."""
    scenario = _scenario(number)
    size = scenario.map_manager.map_size
    dry = {(tile.x, tile.y) for tile in scenario.map_manager.terrain if tile.terrain_id != DEEP_WATER}
    assert all((int(unit.x), int(unit.y)) in dry for units in scenario.unit_manager.units for unit in units)
    cells = 0
    left = set(dry)
    while left:
        todo, cell = [left.pop()], set[tuple[int, int]]()
        while todo:
            x, y = todo.pop()
            cell.add((x, y))
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near in left:
                    left.remove(near)
                    todo.append(near)
        xs, ys = [x for x, _ in cell], [y for _, y in cell]
        around = {
            (x, y)
            for x in range(max(0, min(xs) - WATER), min(size, max(xs) + WATER + 1))
            for y in range(max(0, min(ys) - WATER), min(size, max(ys) + WATER + 1))
        }
        assert around & dry == cell
        cells += 1
    shared = {part for entry in MAPS[number] for part in entry.parts if part.shared} | {PERSON}
    assert cells == len(MAPS[number]) + len(shared)


@each_map
def test_nobody_wins_and_only_the_person_is_human(number: int) -> None:
    scenario = _scenario(number)
    active = [player for player in scenario.player_manager.players[1:] if player.active]
    assert [player.human for player in active] == [True] + [False] * (len(active) - 1)
    with_ai = [player for player in active[1:] if player.ai_type != NO_AI]
    ours_ = {script(name) for name in SCRIPTS}
    others = {player.ai_script for player in with_ai if player.ai_script not in ours_}
    # The general opponent, and the script that reads the mark of a group (suite/mark.py).
    heads = ("; The general opponent of the missions.", "; Reads the mark", "; One who gives up at a set time")
    assert all(str(each).startswith(heads) for each in others)
    effects = {effect.effect_type for trigger in scenario.trigger_manager.triggers for effect in trigger.effects}
    assert EffectId.DECLARE_VICTORY not in effects


def test_every_test_can_be_built_alone() -> None:
    for entry in ENTRIES:
        alone = built([entry])
        assert alone.scenario.map_manager.map_size == 120
        assert alone.names == (entry.name,)


def test_the_suite_has_tests_that_must_fail() -> None:
    assert [entry.name for entry in ENTRIES if entry.broken] == [
        "wall, no order (must FAIL)",
        "soldier who stands (must FAIL)",
        "flag: own fewer (must FAIL)",
    ]


# What a test shows


def _shown(scenario: Scenario, seen: Callable[[int, Trigger], bool], end: int = 200) -> list[str]:
    """Run the triggers second by second, and return the lines on the screen. `seen` answers what is no timer."""
    triggers = {trigger.trigger_id: trigger for trigger in scenario.trigger_manager.triggers}
    active = {number: 0 for number, trigger in triggers.items() if trigger.enabled}
    for now in range(1, end):
        for number, since in list(active.items()):
            trigger = triggers[number]
            if number not in active or not all(
                now - since >= int(each.timer or 0) if each.condition_type == ConditionId.TIMER else seen(now, trigger)
                for each in trigger.conditions
            ):
                continue
            del active[number]
            for effect in trigger.effects:
                if effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                    _ = active.setdefault(int(effect.trigger_id or 0), now)
                if effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
                    _ = active.pop(int(effect.trigger_id or 0), None)
    return [triggers[number].short_description for number in active if triggers[number].display_on_screen]


def _entry(build: Callable[[Cell], None], *parts: Part) -> Entry:
    return Entry("a test", "Something is true", (10, 10), parts or (PERSON,), build)


def _demanding(cell: Cell) -> None:
    (soldier,) = cell.put(PERSON, SOLDIER, (3, 3))
    cell.needs("he is there", Window(5, 10), owns(1, SOLDIER))
    cell.must("he falls", Window(20, 40), destroyed(soldier))
    cell.never("a second one comes", Window(20, 60), owns(1, SOLDIER, 2))
    cell.spoils("the ground shakes", Window(45, 50), owns(1, SOLDIER, 4))
    cell.note("it is late", Window(30, 50), owns(1, SOLDIER, 3))


@pytest.mark.parametrize(
    ("moments", "line"),
    [
        ({"see he is there": 6, "see he falls": 30}, ["good"]),
        ({"see he is there": 6}, ["FAILED, he falls"]),
        ({"see he is there": 6, "see he falls": 41}, ["FAILED, he falls"]),
        ({"see he falls": 30}, ["not measured, he is there"]),
        ({"see he is there": 6, "see he falls": 30, "a second one comes": 44}, ["FAILED, a second one comes"]),
        ({"see he is there": 6, "see he falls": 30, "a second one comes": 61}, ["good"]),
        ({"see he is there": 6, "see he falls": 30, "note it is late": 35}, ["good", "it is late"]),
        # An end came first, and what is forbidden comes true later.
        ({"a second one comes": 45}, ["not measured, he is there"]),
        ({"see he is there": 6, "the ground shakes": 46, "a second one comes": 55}, ["FAILED, he falls"]),
        ({"see he is there": 6, "see he falls": 30, "the ground shakes": 46}, ["not measured, the ground shakes"]),
    ],
)
def test_shows_one_result(moments: dict[str, int], line: list[str]) -> None:
    made = built([_entry(_demanding)])

    def seen(now: int, trigger: Trigger) -> bool:
        return any(trigger.name.endswith(name) and now == moment for name, moment in moments.items())

    assert sorted(_shown(made.scenario, seen)) == sorted(f"01 a test: {each}" for each in line)
    assert _shown(made.scenario, seen, end=3) == ["01 a test: not measured yet"]


@each_map
def test_the_suite_is_over_after_its_last_result(number: int) -> None:
    lines = _shown(_scenario(number), lambda _now, _trigger: False, end=1200)
    assert len(lines) == len(MAPS[number])
    assert not [line for line in lines if "yet" in line]


# What it refuses


def test_refuses_a_plan_that_cannot_be_true() -> None:
    nothing = _entry(lambda _cell: None)
    with pytest.raises(ValueError, match="says nothing about what is good"):
        _ = built([nothing])
    with pytest.raises(ValueError, match="same name"):
        _ = planned([nothing, nothing])
    with pytest.raises(ValueError, match="never open"):
        _ = built([_entry(lambda cell: cell.must("x", Window(5, 5), owns(1, SOLDIER)))])
    with pytest.raises(ValueError, match="outside of the cell"):
        _ = built([_entry(lambda cell: cell.send(5, PERSON, [], (10, 3)))])
    crowd = [ours(f"Player {number}") for number in range(8)]
    with pytest.raises(ValueError, match="does not fit on any map"):
        _ = planned([_entry(_demanding, PERSON, *crowd)])
    with pytest.raises(ValueError, match="do not fit on one map"):
        _ = built([_entry(_demanding, PERSON, *crowd)])


def test_players_see_each_other_as_the_tests_say() -> None:
    guard = ours("Guard")
    peace = _entry(_demanding, PERSON, guard, FOE, FRIEND)
    war = replace(peace, name="war", enemies=((guard, PERSON),))
    players = built([war]).scenario.player_manager.players
    # The person, the foe, the friend and then the guard.
    assert [int(each) for each in (players[1].diplomacy or [])[1:4]] == [ENEMY, 0, ENEMY]
    assert [int(each) for each in (players[4].diplomacy or [])[:3]] == [ENEMY, 1, 1]
    with pytest.raises(ValueError, match="do not agree"):
        _ = built([peace, war])


def test_a_second_map_comes_when_the_players_run_out() -> None:
    many = [replace(_entry(_demanding, PERSON, ours(f"Player {number}")), name=f"{number}") for number in range(9)]
    assert [len(entries) for entries in planned(many)] == [7, 2]


# The command and the scripts


def test_saves_maps_and_never_writes_over_one(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["suite", str(tmp_path), "--test", "one Priest"]) == 0
    said = capsys.readouterr().out
    target = tmp_path / "canticle-suite-alone.aoe2scenario"
    assert "01 one Priest: One Priest alone keeps a player in the game" in said
    assert opened(target).map_manager.map_size == 120
    before = target.read_bytes()
    assert main(["suite", str(tmp_path), "--test", "one Priest"]) == 2
    assert target.name in capsys.readouterr().err
    assert target.read_bytes() == before
    assert main(["suite", str(tmp_path), "--test", "no such"]) == 2
    assert "No test is called no such" in capsys.readouterr().err


def test_the_same_code_makes_the_same_maps(tmp_path: Path) -> None:
    """A plan names a map by its hash."""
    for folder in ("a", "b"):
        assert main(["suite", str(tmp_path / folder), "--test", "War Chest"]) == 0
    first, second = (tmp_path / folder / "canticle-suite-alone.aoe2scenario" for folder in ("a", "b"))
    assert first.read_bytes() == second.read_bytes()


@pytest.mark.parametrize("name", SCRIPTS)
def test_a_script_has_whole_rules(name: str) -> None:
    code = re.sub(";.*", "", script(name))
    assert code.count("(") == code.count(")")
    assert code.count("(defrule") == code.count("=>")


@pytest.mark.parametrize("name", ["still", "town"])
def test_a_guard_and_a_town_never_attack_or_take_what_is_nobody_s(name: str) -> None:
    code = re.sub(";.*", "", script(name))
    assert "sn-number-attack-groups 0" in code
    assert "attack-now" not in code
    assert "sn-allow-capturing-gaia-units 0" in code


def test_only_a_man_who_was_aboard_vanishes_at_the_shore() -> None:
    (entry,) = (each for each in ENTRIES if each.name == "landing, substitute")
    triggers = built([entry]).scenario.trigger_manager.triggers
    removed = [
        (effect.selected_object_ids, [each.unit_object for each in trigger.conditions if each.unit_object != -1])
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.REMOVE_OBJECT
    ]
    assert len(removed) == 16
    assert all(men == looked_at for men, looked_at in removed)


def test_waves_that_meet_report_as_soon_as_one_has_fallen() -> None:
    """In the game they fought, and the line still said that the test was not measured yet."""
    (entry,) = (each for each in ENTRIES if each.name == "waves meet")
    scenario = built([entry]).scenario

    def seen(now: int, trigger: Trigger) -> bool:
        asked = {condition.condition_type for condition in trigger.conditions}
        if ConditionId.OWN_FEWER_OBJECTS in asked:
            return now >= 40
        return "set off" in trigger.name and now >= 30

    assert "one of them fell" in _shown(scenario, seen, end=45)[-1]
    assert any(line.endswith("waves meet: good") for line in _shown(scenario, seen, end=150))
    areas = [
        (each.area_x2 - each.area_x1 + 1)
        for trigger in scenario.trigger_manager.triggers
        if "see the men of" in trigger.name
        for each in trigger.conditions
    ]
    assert len(areas) == 2
    assert min(areas) >= 30  # They may meet anywhere on their way.


def test_a_harasser_who_sees_nobody_stays() -> None:
    """The last rule sends him away from a foe, so it must ask whether there is one."""
    assert "(goal gl-foe-seen 1)" in script("harasser").rpartition("(defrule")[2]


def test_what_is_left_of_a_source_is_counted_in_a_way_that_the_game_understands() -> None:
    """The game counts nothing of nobody's into a variable, and it calls a bush with berries dead."""
    berries, dead = 59, 3
    scenario = built([entry for entry in ENTRIES if entry.name in {"wood that lasts", "food that lasts"}]).scenario
    triggers = scenario.trigger_manager.triggers
    effects = [effect.effect_type for trigger in triggers for effect in trigger.effects]
    asked = [each for trigger in triggers for each in trigger.conditions if each.object_list == berries]
    assert EffectId.COUNT_UNITS_INTO_VARIABLE not in effects
    assert {condition.object_state for condition in asked} == {dead}


def test_a_landing_begins_with_the_order_to_garrison_and_ends_on_a_beach() -> None:
    """Without either of the two, nobody came ashore in the game."""
    garrison, beach = 7, 2
    scenario = built([entry for entry in ENTRIES if entry.name == "landing, by triggers"]).scenario
    by_name = {trigger.name.partition(": ")[2]: trigger for trigger in scenario.trigger_manager.triggers}
    assert by_name["go aboard"].effects[0].action_type == garrison
    for name in ("unload", "unload in another way"):
        goal = by_name[name].effects[0]
        assert scenario.map_manager.get_tile(goal.location_x, goal.location_y).terrain_id == beach


def test_the_map_of_the_flags_shows_what_a_dead_object_does() -> None:
    assert [entry.name for entry in ENTRIES if "dead" in entry.name] == ["flag: one of two is dead"]


def test_the_tests_of_the_flag_lie_on_one_small_map(tmp_path: Path) -> None:
    assert main(["suite", str(tmp_path), "--test", "flag"]) == 0
    assert [path.name for path in tmp_path.iterdir()] == ["canticle-suite-alone.aoe2scenario"]
