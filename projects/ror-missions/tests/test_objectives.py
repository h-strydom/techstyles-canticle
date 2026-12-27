"""Writes one objective for each goal of a mission, with its watchers and counters."""

from functools import cache
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.comfort import switched_on
from ror_missions.command import main
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import _tell, short_name, wanted  # pyright: ignore[reportPrivateUsage] the texts alone
from ror_missions.objectives import goal_lines, short, table
from ror_missions.original_files import kept_texts
from scenarios.library import Scenario, Trigger, blank, opened


@cache
def _built(name: str) -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original, comfort = load(mission), switched_on()
    made = wanted(original, name, comfort)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    scenario = blank()
    reader = end(scenario, made, {thing.id: thing.id for thing in things}, name, comfort)
    _tell(scenario, made, kept_texts(KEPT), name, reader)
    return scenario


def _objectives(name: str) -> list[Trigger]:
    return [each for each in _built(name).trigger_manager.triggers if each.display_as_objective and each.enabled]


def _names() -> list[str]:
    return [short_name(mission) for mission in all_missions(KEPT)]


def test_the_table_names_lines_and_conditions_that_every_mission_has() -> None:
    texts = kept_texts(KEPT)
    assert set(table()) == set(_names())
    for mission in all_missions(KEPT):
        name, original = short_name(mission), load(mission)
        known, lines = table()[name], goal_lines(texts[original.messages[0]])
        conditions = list(dict.fromkeys(you(original).conditions))
        goals = [goal["line"] for goal in known["goals"]]
        header = [known["header"]] if "header" in known else []
        hints = known.get("hints", [])
        assert not set(goals) & set(hints), name  # A goal is no hint.
        assert all(0 <= line < len(lines) for line in [*goals, *header, *hints]), name
        seen = {number for goal in known["goals"] for number in goal.get("conditions", [])}
        assert seen <= set(range(len(conditions))), name
        if not any("fallen" in goal or "age" in goal for goal in known["goals"]):
            assert seen == set(range(len(conditions))), name  # Nothing that wins is left out.


@pytest.mark.parametrize("name", ["ascent-of-egypt-1", "glory-of-greece-4", "the-rise-of-rome-1"])
def test_each_goal_is_an_objective_of_its_own_with_the_original_words(name: str) -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    lines = goal_lines(kept_texts(KEPT)[load(mission).messages[0]])
    found = [each.short_description.split("\n")[0] for each in _objectives(name)]
    assert found == [f"+ {short(lines[goal['line']])}" for goal in table()[name]["goals"]]


def test_the_screen_has_the_short_words() -> None:
    assert short("• Capture the Spartan baggage train (represented by four Artifacts).") == (
        "Capture the Spartan baggage train."
    )
    assert short("Build a Wonder. To do this you must:") == "Build a Wonder."


def test_points_that_are_no_goals_stand_first_in_the_hints() -> None:
    hints = _built("ascent-of-egypt-1").message_manager.hints
    assert hints.startswith("• Your Town Center supports only 4 villagers\n• Houses cost 30 wood each\n")
    assert "must build 1 House" not in hints  # The hints of the original say it already.
    assert "• " not in _objectives("ascent-of-egypt-1")[0].description


def test_the_goals_of_hunting_and_the_dawn_of_an_age() -> None:
    assert [each.short_description for each in _objectives("ascent-of-egypt-1")] == [
        "+ Grow your tribe to 7 villagers.\nVillagers: <Villagers> of 7"
    ]
    assert len(_objectives("ascent-of-egypt-4")) == 3


def test_a_goal_that_can_be_undone_waits_anew() -> None:
    triggers = _built("glory-of-greece-4").trigger_manager.triggers
    hector, _, treasure = _objectives("glory-of-greece-4")
    assert [each.effect_type for each in hector.effects] == []  # Nobody comes back from the dead.
    (undone,) = (each for each in triggers if each.name == f"{treasure.name}: undone")
    assert not undone.enabled
    assert [(each.condition_type, each.inverted == 1) for each in undone.conditions] == [
        (ConditionId.CAPTURE_OBJECT, True)
    ]
    assert [each.trigger_id for each in treasure.effects] == [undone.trigger_id]
    assert [each.trigger_id for each in undone.effects] == [treasure.trigger_id]


def test_a_counter_goes_up_and_down() -> None:
    triggers = _built("ascent-of-egypt-1").trigger_manager.triggers
    changes = [
        (effect.quantity, effect.operation)
        for each in triggers
        if each.name.startswith("Villagers counted")
        for effect in each.effects
        if effect.effect_type == EffectId.CHANGE_VARIABLE
    ]
    assert changes == [(1, 2), (1, 3)] * 7


def test_a_discovery_is_told_at_once_and_vanishes() -> None:
    triggers = _built("ascent-of-egypt-3").trigger_manager.triggers
    mine = [each for each in triggers if each.name.startswith("Egypt") and "finds the Discovery" in each.name]
    told = [each for each in triggers if any(e.effect_type == EffectId.REMOVE_OBJECT for e in each.effects)]
    assert told
    assert all(any("<Discoveries> of 5" in (e.message or "") for e in each.effects) for each in told)
    assert len(mine) in (0, len(told))


@pytest.mark.parametrize("name", _names())
def test_every_objective_has_something_that_completes_it(name: str) -> None:
    assert _objectives(name), name
    for each in _objectives(name):
        assert each.conditions, each.name
        unmarked = each.header or "Alternatively" in each.description or "<Lower Egypt food>" in each.description
        assert unmarked or each.description.startswith(("+ ", "- ")), each.description


def test_makes_the_test_of_the_forms(tmp_path: Path) -> None:
    assert main(["goals", str(tmp_path / "made")]) == 0
    rome, aoe2 = sorted((tmp_path / "made").iterdir(), reverse=True)
    for path in (rome, aoe2):
        shown = [each.short_description for each in opened(path).trigger_manager.triggers if each.display_as_objective]
        assert {"+ A plus", "+ I two Houses", "+ J Houses: <Houses> of 3", "- L 0 of 3 Houses"} <= set(shown)
    assert main(["goals", str(tmp_path / "made")]) == 2
