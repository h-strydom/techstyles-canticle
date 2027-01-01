"""Adds our own words where the original's words leave out a way to win or lose, or promise something else.

The story on the slides is read by the original's voice, so it stays word for word, but for the look of a Discovery
(texts.md). our_words.json holds what we say beside it: an objective that no goal of the file has, a hint, a message in
the middle of the screen, and an objective for who must survive.
"""

import json
import re
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast

from ror_missions.ending import Reader
from ror_missions.goals import label, you
from ror_missions.originals import Original
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

BELOW_THE_GOALS = 50  # The goals have the order 100 and down (objectives.py).
SAID_AT_START, SHOWN = 3, 20  # Seconds. The version is said after it (layout.py).
READ_BEFORE_THE_END = 8  # Seconds. A victory ends the game at once, and takes every message with it.
SET, SUBTRACT = 1, 3  # Operations on a variable.
_VICTORY, _ACTIVATE = 13, 8  # Effects.
_DESTROYED, _DEFEATED = 6, 13  # Conditions.


class _Lost(TypedDict):
    screen: NotRequired[str]  # Our objective, with {} where those who live are counted. Not where a line says it.
    full: NotRequired[str]
    fallen: NotRequired[int]  # The ally whose defeat loses the mission.
    message: str


class _Words(TypedDict):
    defeat: NotRequired[str]  # The objective for the defeat of the others, where that wins too.
    also: NotRequired[list[str]]
    hints: NotRequired[list[str]]
    message: NotRequired[str]
    lost: NotRequired[_Lost]


@cache
def _table() -> dict[str, _Words]:
    content = files("ror_missions").joinpath("our_words.json").read_text(encoding="utf-8")
    return cast("dict[str, _Words]", json.loads(content))


def hints(mission: str) -> list[str]:
    return _table().get(mission, {}).get("hints", [])


def numbered(originals: str, ours: list[str]) -> list[str]:
    """Number our hints on from the original's, where the original numbers its own."""
    numbers = [int(str(found[1])) for found in re.finditer(r"^\s*(\d+)\.", originals, re.MULTILINE)]
    if not numbers:
        return ours
    return [f"{number}. {hint}" for number, hint in enumerate(ours, max(numbers) + 1)]


def _message(trigger: Trigger, person: int, message: str) -> None:
    _ = trigger.new_effect.display_instructions(source_player=person, display_time=SHOWN, message=message)


def _objective(scenario: Scenario, says: str, order: int, full: str = "") -> None:
    made = new_trigger(scenario, f"objective: {says}")
    made.description, made.short_description = "\n".join(filter(None, (says, full))), says
    made.display_as_objective = made.display_on_screen = True
    made.description_order = order
    _ = made.new_condition.timer(timer=FOREVER)


def _defeat_wins(scenario: Scenario, winner: str) -> bool:
    """See whether there is a way to win that asks for the defeat of others and nothing else.

    It is not so in a mission that is converted without our comfort, and then no objective may offer it.
    """
    return any(
        trigger.name.startswith(f"{winner} wins: ")
        and all(condition.condition_type == _DEFEATED for condition in trigger.conditions)
        for trigger in scenario.trigger_manager.triggers
    )


def _wins_for_others(scenario: Scenario, person: int) -> list[Trigger]:
    return [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(e.effect_type == _VICTORY and e.source_player != person for e in trigger.effects)
    ]


def _dear(wins: list[Trigger]) -> list[int]:
    """Give the things whose death alone wins for an opponent, by their numbers on the map."""
    return sorted(
        {
            condition.unit_object
            for trigger in wins
            if all(condition.condition_type == _DESTROYED for condition in trigger.conditions)
            for condition in trigger.conditions
        }
    )


def _living(scenario: Scenario, reader: Reader, things: list[int]) -> str:
    """Count how many of the things are left, and return what shows the number."""
    variable = reader.variable()
    _ = scenario.trigger_manager.add_variable("Alive", variable)
    all_there = new_trigger(scenario, "All are alive at the start")
    _ = all_there.new_effect.change_variable(quantity=len(things), operation=SET, variable=variable)
    for thing in things:
        dead = new_trigger(scenario, "One has died")
        _ = dead.new_condition.destroy_object(unit_object=thing)
        _ = dead.new_effect.change_variable(quantity=1, operation=SUBTRACT, variable=variable)
    return f"<Alive>/{len(things)}"


def _tell_before_the_end(scenario: Scenario, person: int, lost: Trigger, message: str) -> Trigger:
    ((place, victory),) = ((n, e) for n, e in enumerate(lost.effects) if e.effect_type == _VICTORY)
    winner = victory.source_player
    over = new_trigger(scenario, lost.name)
    over.enabled = False
    _ = over.new_condition.timer(timer=READ_BEFORE_THE_END)
    _ = over.new_effect.declare_victory(source_player=winner, enabled=1)
    lost.remove_effect(effect_index=place)
    _message(lost, person, message)
    _ = lost.new_effect.activate_trigger(trigger_id=over.trigger_id)
    return over


def _wins_of(scenario: Scenario, person: int) -> list[Trigger]:
    """Give the triggers by which the person wins, and those that switch such a one on."""
    triggers = scenario.trigger_manager.triggers
    found = {
        trigger.trigger_id
        for trigger in triggers
        if any(e.effect_type == _VICTORY and e.source_player == person for e in trigger.effects)
    }
    while (
        more := {
            trigger.trigger_id
            for trigger in triggers
            if any(e.effect_type == _ACTIVATE and e.trigger_id in found for e in trigger.effects)
        }
        - found
    ):
        found |= more
    return [trigger for trigger in triggers if trigger.trigger_id in found]


def _whoever_is_first(scenario: Scenario, person: int, told: list[Trigger], over: list[Trigger]) -> None:
    """Keep a loss that is being told from turning into a win, and a win from being followed by the loss."""
    for mine in _wins_of(scenario, person):
        for lost in told:
            _ = lost.new_effect.deactivate_trigger(trigger_id=mine.trigger_id)
        if not any(e.effect_type == _VICTORY for e in mine.effects):
            continue  # It only makes a win possible, so the loss still counts.
        for other in (*told, *over):
            _ = mine.new_effect.deactivate_trigger(trigger_id=other.trigger_id)


def _lost(scenario: Scenario, reader: Reader, person: int, words: _Lost) -> None:
    """Say who must survive, because their death wins for an opponent, and why when he wins."""
    wins = _wins_for_others(scenario, person)
    things = _dear(wins)
    if says := words.get("screen", ""):
        if "{}" in says:
            says = says.format(_living(scenario, reader, things))
        _objective(scenario, says, BELOW_THE_GOALS, words.get("full", ""))
    told = [
        trigger
        for trigger in wins
        if any(
            (c.condition_type == _DESTROYED and c.unit_object in things)
            or (c.condition_type == _DEFEATED and c.source_player == words.get("fallen"))
            for c in trigger.conditions
        )
    ]
    over = [_tell_before_the_end(scenario, person, trigger, words["message"]) for trigger in told]
    _whoever_is_first(scenario, person, told, over)


def message_to(trigger: Trigger, person: int, message: str) -> None:
    _message(trigger, person, message)


def defeat_after_words(
    scenario: Scenario, person: int, told: list[Trigger], message: str, also_off: list[Trigger]
) -> None:
    """Make the person lose by any one of `told`, which hold the victory of an opponent, as _lost does for a death.

    `also_off` can only lead to words or to these triggers, and stop with the first end of the mission.
    """
    over = [_tell_before_the_end(scenario, person, lost, message) for lost in told]
    for lost in told:
        for other in (*told, *also_off):
            if other is not lost:
                _ = lost.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
    _whoever_is_first(scenario, person, told, [*over, *also_off])


def write(scenario: Scenario, reader: Reader, original: Original, mission: str) -> None:
    """Add what we say in this mission beside the original's words."""
    if (words := _table().get(mission)) is None:
        return
    person = you(original)
    also = list(words.get("also", []))
    if "defeat" in words and _defeat_wins(scenario, label(person)):
        also.append(words["defeat"])
    for place, says in enumerate(also):
        _objective(scenario, says, BELOW_THE_GOALS - 1 - place)
    if message := words.get("message"):
        start = new_trigger(scenario, "Says what is otherwise here")
        _ = start.new_condition.timer(timer=SAID_AT_START)
        _message(start, person.number, message)
    if lost := words.get("lost"):
        _lost(scenario, reader, person.number, lost)
