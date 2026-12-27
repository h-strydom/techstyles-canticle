"""Shows on the screen how far an opponent is with a stock of food that wins the mission for him.

One line shows a variable, which follows his food in steps of 100: Return of Rome showed a variable by its name in an
objective (EXP-20261226-01). An older test said that it shows none (fact 149 in research/old-findings.md). Until this
has run again, `AS_VARIABLE` can give the other form: a line for each step of an eighth, of which one shows.
"""

from collections.abc import Callable
from itertools import pairwise

from ror_missions.goals import label, you
from ror_missions.originals import Original, Player
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

FOOD = 0  # The number of the stock, in both games.
STEPS = 8
AS_VARIABLE, STEP = True, 100
ADD, SUBTRACT = 2, 3  # Operations on a variable.


def _line(scenario: Scenario, text: str) -> Trigger:
    line = new_trigger(scenario, text)
    line.description = line.short_description = text
    line.display_on_screen = line.display_as_objective = True
    line.enabled = False
    _ = line.new_condition.timer(timer=FOREVER)  # Without a condition it would be done at once.
    return line


def _steps(scenario: Scenario, player: Player, goal: int) -> None:
    """Change the line each time his food passes a step, also on the way down."""
    marks = [goal * step // STEPS for step in range(STEPS + 1)]
    lines = [_line(scenario, f"{player.name}: {low} to {high} of {goal} food") for low, high in pairwise(marks)]
    watches = [new_trigger(scenario, f"{label(player)} has {low} food") for low in marks[:-1]]
    for place, watch in enumerate(watches):
        for amount, fewer in ((marks[place], False), (marks[place + 1], True)):
            _ = watch.new_condition.accumulate_attribute(
                quantity=amount, attribute=FOOD, source_player=player.number, inverted=int(fewer)
            )
        _ = watch.new_effect.activate_trigger(trigger_id=lines[place].trigger_id)
        for other in range(STEPS):
            if other != place:
                _ = watch.new_effect.deactivate_trigger(trigger_id=lines[other].trigger_id)
                _ = watch.new_effect.activate_trigger(trigger_id=watches[other].trigger_id)


def _counted(scenario: Scenario, player: Player, goal: int, number: int) -> None:
    """Show one line with a variable, which goes up and down with his food."""
    name = f"{player.name} food"
    _ = scenario.trigger_manager.add_variable(name, number)
    line = _line(scenario, f"{player.name}: <{name}> of {goal} food")
    line.enabled = True
    for mark in range(STEP, goal + 1, STEP):
        up = new_trigger(scenario, f"{label(player)} has {mark} food")
        down = new_trigger(scenario, f"{label(player)} has less than {mark} food")
        down.enabled = False
        for trigger, fewer, operation, other in ((up, False, ADD, down), (down, True, SUBTRACT, up)):
            _ = trigger.new_condition.accumulate_attribute(
                quantity=mark, attribute=FOOD, source_player=player.number, inverted=int(fewer)
            )
            _ = trigger.new_effect.change_variable(quantity=STEP, operation=operation, variable=number)
            _ = trigger.new_effect.activate_trigger(trigger_id=other.trigger_id)


def show_race(scenario: Scenario, original: Original, variable: Callable[[], int]) -> None:
    """Add the lines for every opponent who wins with food."""
    for player in original.players:
        if player is you(original):
            continue
        for condition in player.conditions:
            if condition.kind == "have" and condition.number == FOOD:
                if AS_VARIABLE:
                    _counted(scenario, player, condition.amount, variable())
                else:
                    _steps(scenario, player, condition.amount)
