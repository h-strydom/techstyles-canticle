"""Adds our own words where the original's words leave out a way to win or lose, or promise something else.

The story on the slides is read by the original's voice, so it stays word for word, but for the look of a Discovery
(texts.md). our_words.json holds what we say beside it: an objective that no goal of the file has, a hint, a message in
the middle of the screen, and a counter for what you may not lose.
"""

import json
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast

from ror_missions.ending import Reader
from ror_missions.goals import label, you
from ror_missions.originals import Condition, Original
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

BELOW_THE_GOALS = 50  # The goals have the order 100 and down (objectives.py).
SAID_AT_START, SHOWN = 3, 20  # Seconds. The version is said after it (layout.py).
READ_BEFORE_THE_END = 8  # Seconds. A victory ends the game at once, and takes every message with it.
ADD = 2
_VICTORY, _DEFEATED = 13, 13  # An effect and a condition, which have the same number.


class _Lost(TypedDict):
    screen: str  # With {} for the counter.
    full: str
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


def _count_the_lost(scenario: Scenario, reader: Reader, original: Original, condition: Condition, words: _Lost) -> None:
    """Show how many of those are dead whose death wins for an opponent, and say why when he wins."""
    owner = original.players[condition.player - 1]
    things = [thing for thing in owner.objects if thing.kind == condition.object_kind]
    name = "Villagers lost"
    variable = reader.variable()
    _ = scenario.trigger_manager.add_variable(name, variable)
    for thing in things:
        dead = new_trigger(scenario, f"{name} counted")
        _ = reader.lost(name, thing).steps[0](dead)
        _ = dead.new_effect.change_variable(quantity=1, operation=ADD, variable=variable)
    _objective(scenario, words["screen"].format(f"<{name}>/{condition.number}"), BELOW_THE_GOALS, words["full"])


def _tell_before_the_end(scenario: Scenario, person: int, winner: int, name: str, message: str) -> None:
    (lost,) = (
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(e.effect_type == _VICTORY and e.source_player == winner for e in trigger.effects)
        and trigger.name.endswith(name)
    )
    over = new_trigger(scenario, lost.name)
    over.enabled = False
    _ = over.new_condition.timer(timer=READ_BEFORE_THE_END)
    _ = over.new_effect.declare_victory(source_player=winner, enabled=1)
    lost.remove_effect(effect_index=0)
    _message(lost, person, message)
    _ = lost.new_effect.activate_trigger(trigger_id=over.trigger_id)


def _lost(scenario: Scenario, reader: Reader, original: Original, words: _Lost) -> None:
    for opponent in original.players[1:]:
        for condition in opponent.conditions:
            if condition.kind == "destroy several" and condition.player == you(original).number:
                _count_the_lost(scenario, reader, original, condition, words)
                _tell_before_the_end(scenario, you(original).number, opponent.number, " destroyed", words["message"])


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
        _lost(scenario, reader, original, lost)
