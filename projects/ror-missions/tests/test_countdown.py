"""The owner, 2026-12-27, on the last mission of Greece: "no wonder countdown starts"."""

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.comfort import switched_on
from ror_missions.countdown import SET, SUBTRACT, YEARS
from ror_missions.ending import HELD_SECONDS, end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from scenarios.library import Scenario, Trigger, blank


def _ended(name: str) -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original, scenario = load(mission), blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
    return scenario


def _changes(trigger: Trigger, variable: int) -> list[tuple[int, int]]:
    return [
        (each.operation, int(each.quantity))
        for each in trigger.effects
        if each.effect_type == EffectId.CHANGE_VARIABLE and each.variable == variable
    ]


@pytest.mark.parametrize("who", ["Macedonians", "Satrapy of Lydia", "Satrapy of Eber-Nari", "Persian Army"])
def test_the_years_of_a_wonder_stand_on_the_screen_while_it_stands(who: str) -> None:
    manager = _ended("glory-of-greece-8").trigger_manager
    named = {each.name: each for each in manager.triggers}
    line = named[f"{who}, a Wonder: the years on the screen"]
    assert line.short_description == f"<{who}, a Wonder> years left: {who} holds a Wonder"
    assert (line.display_on_screen, line.enabled) == (True, False)
    (variable,) = (each.variable_id for each in manager.variables if each.name == f"{who}, a Wonder")
    begins, counts, lost = (
        next(each for name, each in named.items() if name.startswith(f"{who} (") and name.endswith(what))
        for what in (") holds a Wonder", "still holds a Wonder", "loses a Wonder")
    )
    assert _changes(begins, variable) == [(SET, YEARS)]
    ((operation, passed),) = _changes(counts, variable)
    assert operation == SUBTRACT
    assert passed * HELD_SECONDS == YEARS * counts.conditions[0].timer  # It shows 0 in the second in which he wins.
    assert line.trigger_id in [each.trigger_id for each in begins.effects]
    assert line.trigger_id in [each.trigger_id for each in lost.effects]


def test_no_two_counters_share_a_variable() -> None:
    manager = _ended("glory-of-greece-8").trigger_manager
    numbers = [each.variable_id for each in manager.variables]
    assert len(numbers) == len(set(numbers))
    seconds = {
        each.conditions[0].variable for each in manager.triggers if each.name.endswith("holds a Wonder for 2000 years")
    }
    assert len(seconds) == 4
    assert not seconds & set(numbers)
