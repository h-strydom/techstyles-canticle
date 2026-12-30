"""The owner, 2026-12-28, on the end of Greece: "Standard wonder counter and vision of the wonder not there"."""

import math
from pathlib import Path
from typing import final

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import TimeUnit  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.effect import Effect  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import changes, countdown, ending
from ror_missions import converted as converted_by
from ror_missions.comfort import switched_on
from ror_missions.countdown import HELD_SECONDS
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, short_name
from ror_missions.original_files import kept_texts
from ror_missions.seeing import REVEALER
from ror_missions.settings import all_settings
from ror_missions.signals import BEGUN, LOST, builds_wonder, signal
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
    """The way out if the game does nothing with Clear Timer (try 54): the same timer, anew, for 1 second."""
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


FOUNDATION, FINISHED = 0, 2  # The states of a building that goes up and of one that stands.


@final
class _Sight:
    """The triggers of the sight, played with the Wonder of one opponent at a spot, or with none."""

    def __init__(self, scenario: Scenario, player: int) -> None:
        self.triggers = {each.trigger_id: each for each in scenario.trigger_manager.triggers}
        self.player = player
        self.on = {key for key, each in self.triggers.items() if _of_the_sight(each.name, player) and each.enabled}
        self.signals: set[int] = set()  # What his script has sent.
        self.variables: dict[int, int] = {}
        self.revealers: set[tuple[int, int]] = set()
        self.misses_foundations = False  # "No foundation is there" holds although one is.

    def _holds(self, trigger: Trigger, spot: tuple[int, int], state: int | None) -> bool:
        branches: list[list[bool]] = [[]]
        for each in trigger.conditions:
            if each.condition_type == ConditionId.OR:
                branches.append([])
            elif each.condition_type == ConditionId.OBJECTS_IN_AREA:
                there = (
                    each.source_player == self.player
                    and state == each.object_state
                    and each.area_x1 <= spot[0] <= each.area_x2
                    and each.area_y1 <= spot[1] <= each.area_y2
                )
                missed = self.misses_foundations and state == FOUNDATION and each.inverted == 1
                branches[-1].append(missed or there != (each.inverted == 1))
            elif each.condition_type == ConditionId.AI_SIGNAL:
                branches[-1].append(each.ai_signal in self.signals)
            elif each.condition_type == ConditionId.VARIABLE_VALUE:
                branches[-1].append(self.variables.get(each.variable, 0) == each.quantity)
        return any(all(branch) for branch in branches)

    def play(self, spot: tuple[int, int], state: int | None) -> set[tuple[int, int]]:
        """Run until nothing more fires, and give where revealers stand then. `state` is None without a Wonder."""
        for _ in range(20):
            fired = [key for key in sorted(self.on) if self._holds(self.triggers[key], spot, state)]
            if not fired:
                return self.revealers
            for key in fired:
                self.on.discard(key)
                for effect in self.triggers[key].effects:
                    self._do(effect)
        raise AssertionError("The sight never comes to rest.")

    def _do(self, effect: Effect) -> None:
        if effect.effect_type == EffectId.ACTIVATE_TRIGGER and _of_the_sight(
            self.triggers[effect.trigger_id].name, self.player
        ):
            self.on.add(effect.trigger_id)
        elif effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
            self.on.discard(effect.trigger_id)
        elif effect.effect_type == EffectId.CHANGE_VARIABLE:
            self.variables[effect.variable] = int(effect.quantity)
        elif effect.effect_type == EffectId.CREATE_OBJECT:
            assert (effect.object_list_unit_id, effect.source_player) == (REVEALER, YOU)
            self.revealers.add((effect.location_x, effect.location_y))
        elif effect.effect_type == EffectId.REMOVE_OBJECT:
            assert (effect.object_list_unit_id, effect.source_player) == (REVEALER, YOU)
            self.revealers = {
                (x, y)
                for x, y in self.revealers
                if not (effect.area_x1 <= x <= effect.area_x2 and effect.area_y1 <= y <= effect.area_y2)
            }


def _of_the_sight(name: str, player: int) -> bool:
    """Say whether a trigger makes or takes the sight, or hears the script for it."""
    return "sight of" in name or name.startswith((f"player {player} has begun", f"player {player} has lost"))


def _sees_around(revealers: set[tuple[int, int]], spot: tuple[int, int], size: int) -> None:
    for x in range(max(0, spot[0] - 4), min(size, spot[0] + 5)):
        for y in range(max(0, spot[1] - 4), min(size, spot[1] + 5)):
            assert min(math.dist((x, y), each) for each in revealers) <= 4.5, (x, y)


def _builders() -> list[tuple[str, int]]:
    """Give every opponent whose script builds a Wonder."""
    return [
        (name, int(number))
        for name, players in sorted(all_settings().items())
        for number in players
        if builds_wonder(name, int(number))
    ]


def _spot(mission: str, number: int) -> tuple[int, int]:
    plan = all_settings()[mission][str(number)].get("town", {}).get("monument")
    return (plan["x"], plan["y"]) if plan else (99, 100)


def _ordered(mission: str, number: int) -> bool:
    """Say whether his script builds it at a set place."""
    return "monument" in all_settings()[mission][str(number)].get("town", {})


@pytest.mark.parametrize(("mission", "number"), [each for each in _builders() if _ordered(*each)])
def test_you_see_the_site_at_which_his_script_begins_a_wonder(mission: str, number: int) -> None:
    """Seen at version 982: no condition showed the foundation of Nineveh, so the site stayed black."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    original = load(found)
    spot = _spot(mission, number)
    sight = _Sight(_ended(mission), number)
    assert sight.play(spot, None) == set()
    sight.signals.add(signal(BEGUN, number))  # No condition counts what only goes up.
    _sees_around(sight.play(spot, None), spot, original.width)
    _sees_around(sight.play(spot, FINISHED), spot, original.width)
    sight.signals.add(signal(LOST, number))
    assert sight.play(spot, None) == set()


@pytest.mark.parametrize(
    ("mission", "number"),
    [*(each for each in _builders() if not _ordered(*each)), ("glory-of-greece-8", 2)],  # Lydia's stands.
)
def test_you_see_the_wonder_of_an_enemy_from_its_foundation_on(mission: str, number: int) -> None:
    """The owner, 2026-12-29: "you also need to give us vision of the building wonder"."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    original = load(found)
    lydia = (136, 58)
    spot = lydia if (mission, number) == ("glory-of-greece-8", 2) else _spot(mission, number)
    sight = _Sight(_ended(mission), number)
    assert sight.play(spot, None) == set()
    for state in (FOUNDATION, FINISHED):
        _sees_around(sight.play(spot, state), spot, original.width)
    assert all(0 <= x < original.width and 0 <= y < original.width for x, y in sight.revealers)
    if spot == lydia:
        assert sight.play(spot, None) == set()  # Gone with it.
    _sees_around(sight.play(spot, FOUNDATION), spot, original.width)  # A foundation that is given again.


@pytest.mark.parametrize(("mission", "number"), [each for each in _builders() if not _ordered(*each)])
def test_the_sight_of_a_searched_wonder_is_not_taken_while_it_goes_up(mission: str, number: int) -> None:
    """At version 982 the site of a foundation stayed black: we read that the sight was taken at once."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    original = load(found)
    spot = _spot(mission, number)
    sight = _Sight(_ended(mission), number)
    sight.misses_foundations = True
    _sees_around(sight.play(spot, FOUNDATION), spot, original.width)


def test_your_own_wonder_needs_no_sight_and_the_enemy_gets_none() -> None:
    scenario = _ended("glory-of-greece-8")
    assert _Sight(scenario, YOU).play((5, 170), FINISHED) == set()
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
