"""Holds what our texts say where a mission is otherwise than the original says, and that each way to end it is named.

The story on the slides stays word for word, because the original's voice reads it. ways.json names for each way to
win or lose what an objective says of it, or why none does.
"""

import json
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import layout
from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.goals import goal_text, label, you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import _tell, short_name, wanted  # pyright: ignore[reportPrivateUsage] the texts alone
from ror_missions.original_files import kept_texts
from ror_missions.originals import Original
from ror_missions.our_words import _whoever_is_first  # pyright: ignore[reportPrivateUsage] the rule alone
from scenarios.library import Scenario, Trigger, blank, new_trigger, opened

NAMED = cast(
    "dict[str, dict[str, dict[str, str]]]", json.loads(Path(__file__).with_name("ways.json").read_text("utf-8"))
)
SET, SUBTRACT = 1, 3  # Operations on a variable.
MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}


@lru_cache(maxsize=2)
def _built(name: str, *, comfort_on: bool = True) -> Scenario:
    original, comfort = load(MISSIONS[name]), switched_on()
    if not comfort_on:
        comfort = replace(comfort, conquest={})
    made = wanted(original, name, comfort)
    things = [*made.neutral, *(thing for player in made.players for thing in player.objects)]
    scenario = blank()
    reader = end(scenario, original, {thing.id: thing.id for thing in things}, name, comfort)
    _tell(scenario, original, kept_texts(KEPT), name, reader)
    return scenario


def _triggers(name: str) -> list[Trigger]:
    return cast("list[Trigger]", _built(name).trigger_manager.triggers)


def _objectives(scenario: Scenario) -> str:
    shown = (each for each in scenario.trigger_manager.triggers if each.display_as_objective)
    return "\n".join(f"{each.short_description}\n{each.description}" for each in shown).lower()


def _messages(scenario: Scenario) -> list[str]:
    return [
        effect.message
        for each in scenario.trigger_manager.triggers
        for effect in each.effects
        if effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS
    ]


def _includes_the_goals(original: Original, way: str) -> bool:
    """Say whether whoever has defeated those of this way has met every goal of his own on the way there."""
    fallen = {player.number for player in original.players if f"{label(player)} is defeated" in way.split("; ")}
    goals = you(original).conditions
    return bool(goals) and all(
        (goal.kind.startswith("destroy") or goal.kind == "defeat a player")
        and (
            goal.player in fallen
            or any(goal.target == thing.id for n in fallen for thing in original.players[n - 1].objects)
        )
        for goal in goals
    )


def _ways(name: str) -> set[str]:
    """Give the ways to win and to lose that the file's own goals and a plain defeat do not say already."""
    original = load(MISSIONS[name])
    person = you(original)
    own = "; ".join(dict.fromkeys(goal_text(original, goal) for goal in person.conditions))
    found = set[str]()
    for trigger in _triggers(name):
        for effect in trigger.effects:
            if effect.effect_type != EffectId.DECLARE_VICTORY:
                continue
            way = trigger.name.partition(" wins: ")[2]
            side = "win" if effect.source_player == person.number else "lose"
            if side == "win" and (way == own or _includes_the_goals(original, way)):
                continue
            if way != f"{label(person)} is defeated":
                found.add(f"{side}: {way}")
    return found


@pytest.mark.parametrize("name", list(MISSIONS))
def test_every_way_to_win_and_to_lose_is_named_or_has_a_reason(name: str) -> None:
    known = NAMED.get(name, {})
    assert set(known) == _ways(name)
    shown = _objectives(_built(name))
    for way, entry in known.items():
        ((kind, text),) = entry.items()
        assert kind == "reason" or (kind == "named" and text.lower() in shown), (way, text)


@pytest.mark.parametrize("name", ["ascent-of-egypt-10", "reign-of-the-hittites-2"])
def test_no_objective_offers_a_defeat_that_does_not_win(name: str) -> None:
    assert "alternatively" not in _objectives(_built(name, comfort_on=False))


SPARED = [
    ("glory-of-greece-7", 1),
    ("yamato-1", 2),
    ("the-rise-of-rome-3", 2),
    ("the-rise-of-rome-5", 1),
    ("ave-caesar-1", 3),
    ("ave-caesar-2", 4),
    ("ave-caesar-3", 4),
    ("ave-caesar-4", 2),
    ("enemies-of-rome-1", 3),
]
# What you may not lose and the original names in its own words, with the number of those who win by it.
HELD = [
    ("enemies-of-rome-3", 1),
    ("imperium-romanum-2", 4),
    ("imperium-romanum-4", 3),
    ("the-first-punic-war-1", 2),
    ("the-rise-of-rome-2", 1),
]


def _spared(triggers: list[Trigger]) -> Trigger:
    (line,) = (each for each in triggers if each.display_as_objective and "surviv" in each.short_description)
    return line


@pytest.mark.parametrize(("name", "ends"), SPARED)
def test_what_you_may_not_lose_is_named_from_the_start_and_its_loss_is_told(name: str, ends: int) -> None:
    """The owner: "0/1 Xu FU lost should be 'Xu Fu must Survive'"."""
    triggers = _triggers(name)
    line = _spared(triggers)
    assert line.enabled
    assert line.display_on_screen
    assert line.short_description.startswith("- ")
    assert not [
        each.short_description for each in triggers if each.display_as_objective and "lost" in each.short_description
    ]
    _assert_told_before_the_end(triggers, ends)


@pytest.mark.parametrize(("name", "ends"), HELD)
def test_the_loss_of_what_you_need_is_told(name: str, ends: int) -> None:
    _assert_told_before_the_end(_triggers(name), ends)


def _assert_told_before_the_end(triggers: list[Trigger], ends: int) -> None:
    told = [
        each
        for each in triggers
        if " wins: " in each.name
        and "no Transport" not in each.name  # That loss has a test of its own (test_stranded.py).
        and any(e.effect_type == EffectId.DISPLAY_INSTRUCTIONS and "lost" in e.message for e in each.effects)
    ]
    assert len(told) == ends
    for lost in told:
        # The end comes after the words, so that they can be read.
        assert not [e for e in lost.effects if e.effect_type == EffectId.DECLARE_VICTORY]
        (after,) = (e.trigger_id for e in lost.effects if e.effect_type == EffectId.ACTIVATE_TRIGGER)
        (over,) = (each for each in triggers if each.trigger_id == after)
        assert [e for e in over.effects if e.effect_type == EffectId.DECLARE_VICTORY]


_NAMED_PEOPLE = ["yamato-1", "the-rise-of-rome-5", "enemies-of-rome-1", "ave-caesar-1", "the-rise-of-rome-3"]


@pytest.mark.parametrize("name", _NAMED_PEOPLE)
def test_one_who_must_survive_has_no_counter(name: str) -> None:
    assert "<" not in _spared(_triggers(name)).short_description


def test_the_first_villagers_of_xenophon_are_counted_while_they_live() -> None:
    triggers = _triggers("glory-of-greece-7")
    assert "/4 " in _spared(triggers).short_description
    counting = [each for each in triggers for e in each.effects if e.effect_type == EffectId.CHANGE_VARIABLE]
    (start,) = (e for each in counting for e in each.effects if e.operation == SET and e.quantity == 4)
    deaths = [
        each
        for each in counting
        if [c for c in each.conditions if c.condition_type == ConditionId.DESTROY_OBJECT]
        and [e for e in each.effects if e.variable == start.variable]
    ]
    assert len({each.conditions[0].unit_object for each in deaths}) == 4
    assert {(e.operation, e.quantity) for each in deaths for e in each.effects} == {(SUBTRACT, 1)}
    assert all(each.enabled and not each.looping for each in deaths)


def test_the_hint_of_farming_names_the_egypt_that_is_the_enemy() -> None:
    hints = _built("ascent-of-egypt-6").message_manager.hints
    assert "Upper Egypt" not in hints
    assert "destroyed Lower Egypt" in hints


def test_a_hint_says_what_the_narrator_calls_a_white_horse() -> None:
    told = _built("ascent-of-egypt-3").message_manager
    assert "white horse" not in told.instructions  # The slide as the owner approved it.
    assert "white horse" in told.hints


def test_a_hint_says_how_the_treasure_of_priam_looks() -> None:
    hints = _built("glory-of-greece-4").message_manager.hints
    assert any("Priam" in line and "Artifact" in line for line in hints.splitlines())


def test_where_the_story_promises_otherwise_the_screen_and_the_hints_say_so() -> None:
    scenario = _built("ascent-of-egypt-8")
    assert any("Stone Thrower" in said for said in _messages(scenario))
    assert "Stone Thrower" in scenario.message_manager.hints


def test_alexander_hears_of_the_wonder_of_lydia_without_our_words_over_it() -> None:
    scenario = _built("glory-of-greece-8")
    assert "Only a Wonder" in scenario.message_manager.hints
    assert not [said for said in _messages(scenario) if "Only a Wonder" in said]


@pytest.mark.parametrize("name", ["glory-of-greece-7", "yamato-1", "the-rise-of-rome-5", "enemies-of-rome-1"])
def test_between_a_loss_and_its_end_nobody_else_can_win(name: str, tmp_path: Path) -> None:
    path = layout.convert(MISSIONS[name], tmp_path, switched_on(), kept_texts(KEPT))
    scenario = opened(path)  # Keep it: the library forgets a scenario that nobody holds.
    triggers = cast("list[Trigger]", scenario.trigger_manager.triggers)
    person = you(load(MISSIONS[name])).number

    def victories(trigger: Trigger, *, mine: bool) -> bool:
        return any(
            e.effect_type == EffectId.DECLARE_VICTORY and (e.source_player == person) == mine for e in trigger.effects
        )

    def switched(trigger: Trigger, effect: int) -> set[int]:
        return {e.trigger_id for e in trigger.effects if e.effect_type == effect}

    won = {each.trigger_id for each in triggers if victories(each, mine=True)}
    ends = {each.trigger_id for each in triggers if victories(each, mine=False) and not each.enabled}
    told = [each for each in triggers if switched(each, EffectId.ACTIVATE_TRIGGER) & ends]
    assert won
    assert told
    for lost in told:
        assert won <= switched(lost, EffectId.DEACTIVATE_TRIGGER), lost.name
    for each in triggers:  # Nor one that would switch such a one on again.
        if switched(each, EffectId.ACTIVATE_TRIGGER) & won:
            assert all(each.trigger_id in switched(lost, EffectId.DEACTIVATE_TRIGGER) for lost in told), each.name
    # Whoever has won first stays the winner.
    for each in triggers:
        if each.trigger_id in won:
            assert {one.trigger_id for one in told} | ends <= switched(each, EffectId.DEACTIVATE_TRIGGER), each.name


def test_what_only_makes_a_win_possible_leaves_the_loss_on() -> None:
    scenario = blank()
    opens, win, told, over = (new_trigger(scenario, name) for name in ("opens", "win", "told", "over"))
    _ = opens.new_effect.activate_trigger(trigger_id=win.trigger_id)
    _ = win.new_effect.declare_victory(source_player=1)
    _whoever_is_first(scenario, 1, [told], [over])

    def off(trigger: Trigger) -> set[int]:
        return {e.trigger_id for e in trigger.effects if e.effect_type == EffectId.DEACTIVATE_TRIGGER}

    assert off(told) == {opens.trigger_id, win.trigger_id}
    assert off(win) == {told.trigger_id, over.trigger_id}
    assert off(opens) == set()


def _by_defeat_alone(name: str) -> list[Trigger]:
    """Give the ways of the person to win that ask for the defeat of others and nothing else."""
    person = you(load(MISSIONS[name])).number
    return [
        each
        for each in _triggers(name)
        if any(e.effect_type == EffectId.DECLARE_VICTORY and e.source_player == person for e in each.effects)
        and all(c.condition_type == ConditionId.PLAYER_DEFEATED for c in each.conditions)
    ]


@pytest.mark.parametrize(
    "name",
    ["voices-of-babylon-6", "yamato-1", "yamato-2", "yamato-3", "yamato-5", "ave-caesar-2"],
)
def test_who_has_nobody_to_build_wins_only_by_the_goals(name: str) -> None:
    """The owner, 2026-12-29: "The caravan is a no build mission so defeating all enemies isn't an alternative"."""
    assert not _by_defeat_alone(name)
    assert "alternatively" not in _objectives(_built(name))


@pytest.mark.parametrize("name", ["ascent-of-egypt-5", "voices-of-babylon-1", "reign-of-the-hittites-1"])
def test_who_has_nobody_to_build_still_wins_by_a_goal_to_defeat(name: str) -> None:
    assert _by_defeat_alone(name)
