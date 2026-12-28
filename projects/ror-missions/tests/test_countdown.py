"""The owner, 2026-12-28, on the end of Greece: "Standard wonder counter and vision of the wonder not there"."""

import math
from collections.abc import Iterator
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import TimeUnit  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import changes, countdown, ending
from ror_missions import converted as converted_by
from ror_missions.comfort import switched_on
from ror_missions.countdown import HELD_SECONDS
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, short_name
from ror_missions.original_files import kept_texts
from ror_missions.seeing import REVEALER
from scenarios.library import Scenario, Trigger, blank, opened

HOLDERS = ["Macedonians", "Satrapy of Lydia", "Satrapy of Eber-Nari", "Persian Army"]
YOU = 1


def _ended(name: str) -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original, scenario = load(mission), blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
    return scenario


def _hold(scenario: Scenario, who: str) -> tuple[Trigger, Trigger]:
    """Give the triggers with which he has a Wonder and has lost it."""
    triggers = scenario.trigger_manager.triggers
    begins, lost = (
        next(each for each in triggers if each.name.startswith(f"{who} (") and each.name.endswith(f") {what} a Wonder"))
        for what in ("holds", "loses")
    )
    return begins, lost


def _timer(trigger: Trigger, kind: EffectId) -> int:
    (number,) = (each.timer for each in trigger.effects if each.effect_type == kind)
    return number


@pytest.mark.parametrize("who", HOLDERS)
def test_the_counter_of_the_game_runs_down_while_a_wonder_stands(who: str) -> None:
    begins, lost = _hold(_ended("glory-of-greece-8"), who)
    (shown,) = (each for each in begins.effects if each.effect_type == EffectId.DISPLAY_TIMER)
    colour = "<BLUE>" if who == HOLDERS[0] else "<RED>"
    assert shown.message == f"{colour}{who} holds a Wonder: %d seconds left"
    assert (shown.display_time, shown.time_unit) == (HELD_SECONDS, TimeUnit.SECONDS)
    assert shown.reset_timer == 1  # A new Wonder begins from the top.
    assert _timer(lost, EffectId.CLEAR_TIMER) == shown.timer


def test_the_counter_can_go_without_clear_timer(monkeypatch: pytest.MonkeyPatch) -> None:
    """The way out if the game does nothing with Clear Timer (try 49): the same timer, anew, for 1 second."""
    assert countdown.CLEAR_TIMER_WORKS
    monkeypatch.setattr(countdown, "CLEAR_TIMER_WORKS", False)
    scenario = _ended("glory-of-greece-8")
    for who in HOLDERS:
        begins, lost = _hold(scenario, who)
        (shown,) = (each for each in lost.effects if each.effect_type == EffectId.DISPLAY_TIMER)
        assert (shown.timer, shown.display_time) == (_timer(begins, EffectId.DISPLAY_TIMER), 1)
        assert shown.reset_timer == 1
    kinds = [each.effect_type for trigger in scenario.trigger_manager.triggers for each in trigger.effects]
    assert EffectId.CLEAR_TIMER not in kinds


def test_each_wonder_has_a_counter_of_its_own() -> None:
    scenario = _ended("glory-of-greece-8")
    numbers = [_timer(_hold(scenario, who)[0], EffectId.DISPLAY_TIMER) for who in HOLDERS]
    assert len(set(numbers)) == len(HOLDERS)
    lines = [each.name for each in scenario.trigger_manager.triggers if "years on the screen" in each.name]
    assert lines == []  # One counter, not two.


def _inside(trigger: Trigger, spot: tuple[int, int]) -> bool:
    """Say whether the conditions of a search hold while the only Wonder stands at the spot."""
    x, y = spot
    return all(
        (each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2) != (each.inverted == 1)
        for each in trigger.conditions
        if each.condition_type == ConditionId.OBJECTS_IN_AREA
    )


def _run(scenario: Scenario, first: Trigger, spot: tuple[int, int]) -> Iterator[Trigger]:
    """Give the triggers of the sight that fire after `first` while the Wonder stands at the spot."""
    triggers = {each.trigger_id: each for each in scenario.trigger_manager.triggers}
    waiting = [first]
    while waiting:
        for effect in waiting.pop().effects:
            if effect.effect_type != EffectId.ACTIVATE_TRIGGER:
                continue
            found = triggers[effect.trigger_id]
            if "sight of" in found.name and _inside(found, spot):
                waiting.append(found)
                yield found


def _revealers(triggers: list[Trigger]) -> list[tuple[int, int]]:
    effects = [each for trigger in triggers for each in trigger.effects if each.effect_type == EffectId.CREATE_OBJECT]
    assert {(each.object_list_unit_id, each.source_player) for each in effects} <= {(REVEALER, YOU)}
    return [(each.location_x, each.location_y) for each in effects]


def _sees_around(revealers: list[tuple[int, int]], spot: tuple[int, int], size: int) -> None:
    for x in range(max(0, spot[0] - 4), min(size, spot[0] + 5)):
        for y in range(max(0, spot[1] - 4), min(size, spot[1] + 5)):
            assert min(math.dist((x, y), each) for each in revealers) <= 4.5, (x, y)


@pytest.mark.parametrize(
    ("mission", "who", "spot", "size"),
    [
        ("glory-of-greece-8", "Satrapy of Lydia", (136, 58), 200),  # It stands from the start.
        ("glory-of-greece-8", "Persian Army", (171, 140), 200),  # Built where its builder finds room.
        ("glory-of-greece-8", "Satrapy of Eber-Nari", (0, 199), 200),
        ("imperium-romanum-5", "Huns", (99, 100), 200),
        ("voices-of-babylon-8", "Nineveh", (97, 32), 120),
    ],
)
def test_you_see_the_wonder_of_an_enemy_while_it_counts(
    mission: str, who: str, spot: tuple[int, int], size: int
) -> None:
    scenario = _ended(mission)
    begins, lost = _hold(scenario, who)
    seen = list(_run(scenario, begins, spot))
    revealers = _revealers(seen)
    _sees_around(revealers, spot, size)
    assert all(0 <= x < size and 0 <= y < size for x, y in revealers)
    triggers = {each.trigger_id: each for each in scenario.trigger_manager.triggers}
    takers = [lost] + [  # Where the place was searched, a trigger of the square sees that it is gone.
        triggers[effect.trigger_id]
        for trigger in seen
        for effect in trigger.effects
        if effect.effect_type == EffectId.ACTIVATE_TRIGGER
    ]
    removals = [
        each
        for trigger in takers
        for each in trigger.effects
        if each.effect_type == EffectId.REMOVE_OBJECT and each.object_list_unit_id == REVEALER
    ]
    assert all(
        any(
            each.source_player == YOU and each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2
            for each in removals
        )
        for x, y in revealers
    )


def test_your_own_wonder_needs_no_sight_and_the_enemy_gets_none() -> None:
    scenario = _ended("glory-of-greece-8")
    assert list(_run(scenario, _hold(scenario, HOLDERS[0])[0], (5, 170))) == []
    makes = [
        effect
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if "sight of" in trigger.name and effect.effect_type == EffectId.CREATE_OBJECT
    ]
    assert {each.source_player for each in makes} == {YOU}


def test_a_mission_can_have_the_wonder_victory_of_the_game(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """No mission has it yet: its banner came only when the match before had the same victory (2026-12-27)."""
    assert not changes.counts_wonders_itself("glory-of-greece-8")
    for module in (changes, ending, converted_by):
        monkeypatch.setattr(module, "counts_wonders_itself", "glory-of-greece-8".__eq__)
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "glory-of-greece-8")
    made = opened(convert(mission, tmp_path, switched_on(), kept_texts(KEPT)))
    assert int(made.option_manager.victory_condition) == 0  # Standard.
    _ = converted_by.converted(mission, tmp_path / "again", switched_on(), kept_texts(KEPT))  # The file is right too.
    assert [each.name for each in made.trigger_manager.triggers if "holds a Wonder" in each.name] == []
    assert [each.name for each in made.trigger_manager.triggers if "own 1 Wonder inside" in each.name]
