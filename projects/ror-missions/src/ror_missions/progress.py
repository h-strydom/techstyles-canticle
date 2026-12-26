"""Shows on the screen how far an opponent is with a stock of food that wins the mission for him.

A line of the goals cannot show a changing number here: Return of Rome shows only some stocks in a text, and no
variable of the triggers (fact 149 in research/old-findings.md). So there is a line for each step, and one shows.
"""

from itertools import pairwise

from ror_missions.goals import label, you
from ror_missions.originals import Original, Player
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

FOOD = 0  # The number of the stock, in both games.
STEPS = 8


def _line(scenario: Scenario, text: str) -> Trigger:
    line = new_trigger(scenario, text)
    line.description = line.short_description = f"- {text}"  # No goal that is needed to win (texts.md).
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


def show_race(scenario: Scenario, original: Original) -> None:
    """Add the lines for every opponent who wins with food."""
    for player in original.players:
        if player is you(original):
            continue
        for condition in player.conditions:
            if condition.kind == "have" and condition.number == FOOD:
                _steps(scenario, player, condition.amount)
