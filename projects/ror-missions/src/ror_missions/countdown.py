"""Shows on the screen how many years are left until somebody wins by what he holds.

Nothing showed the time between the first message and the last one, so the owner saw no countdown (2026-12-27).
"""

import re

from ror_missions.originals import Player
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

YEARS, YEARS_A_SECOND = 2000, 2  # The 2000 years of the original last 1000 seconds.
SET, SUBTRACT = 1, 3  # Operations on a variable.


def show_years(
    scenario: Scenario,
    player: Player,
    what: str,
    variable: int,
    triggers: tuple[Trigger, Trigger, list[Trigger]],
) -> None:
    """Show a line while he holds it. The triggers are: he has it, a step of time has passed, and he lost it."""
    begins, counts, breaks = triggers
    held = f"{player.name}, {what}"
    thing = what.removeprefix("all ").removeprefix("a ")
    # Letters and spaces only: with a comma in it the game showed the name itself, and not its number.
    name = " ".join(re.sub(r"[^A-Za-z]+", " ", f"{player.name} {thing} years").split())
    _ = scenario.trigger_manager.add_variable(name, variable)
    says = f"<{name}> years left: {player.name} holds {what}"
    line = new_trigger(scenario, f"{held}: the years on the screen")
    line.description = line.short_description = says
    line.display_on_screen = line.display_as_objective = True
    line.enabled = False
    _ = line.new_condition.timer(timer=FOREVER)  # Without a condition it would be done at once.
    _ = begins.new_effect.change_variable(quantity=YEARS, operation=SET, variable=variable)
    _ = begins.new_effect.activate_trigger(trigger_id=line.trigger_id)
    passed = counts.conditions[0].timer * YEARS_A_SECOND
    _ = counts.new_effect.change_variable(quantity=passed, operation=SUBTRACT, variable=variable)
    for lost in breaks:
        _ = lost.new_effect.deactivate_trigger(trigger_id=line.trigger_id)
