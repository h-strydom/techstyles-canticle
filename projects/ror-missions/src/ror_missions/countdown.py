"""Shows on the screen the counter of the game while somebody holds what wins, with the time that is left.

The line in the objectives that stood here before was no counter to the owner: "Standard wonder counter [...] not
there" (2026-12-28). The effect Display Timer shows its own box under the objectives and counts by itself, seen in
Return of Rome (tries.md). Its years last 5 seconds, so the 1000 seconds are shown as seconds.

A variable counts the time in steps (ending.py), and a wait that was begun goes on after a loss, so after it the first
step comes early. So the counter is shown anew at the first step, and from then on both show the same.
"""

from ror_missions.originals import Player
from scenarios.library import Scenario, Trigger, new_trigger

HELD_SECONDS = 1000  # 2000 years: https://ageofempires.fandom.com/wiki/Wonder_(Age_of_Empires)
_DISPLAY_TIMER = 37  # The effect in a trigger.
_IN_SECONDS = 2  # A unit of the timer.
_LARGER_OR_EQUAL = 4  # A comparison.
# Nobody has seen Clear Timer in the game (try 49). If it does nothing, say False: the counter of what is lost is then
# shown anew for 1 second, and runs out.
CLEAR_TIMER_WORKS = True
YOURS, THEIRS = "<BLUE>", "<RED>"  # A tag colours a timer only at its start (F-0043).


def _unused(scenario: Scenario) -> int:
    used = [
        effect.timer
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == _DISPLAY_TIMER
    ]
    return max(used, default=-1) + 1


def show_counter(
    scenario: Scenario, player: Player, what: str, triggers: tuple[Trigger, Trigger, list[Trigger]], *, mine: bool
) -> None:
    """Count down while he holds it. The triggers are: he has it, a step is counted, and each with which he lost it."""
    begins, counts, breaks = triggers
    number = _unused(scenario)
    name = player.name.replace("\u00a0", " ")
    says = f"{YOURS if mine else THEIRS}{name} holds {what}: %d seconds left"

    def show(trigger: Trigger, seconds: int) -> None:
        _ = trigger.new_effect.display_timer(
            display_time=seconds, time_unit=_IN_SECONDS, timer=number, reset_timer=1, message=says
        )

    step = counts.effects[0]
    size = int(step.quantity)
    right = new_trigger(scenario, f"{player.name} ({player.number}): {what}, the counter set right")
    right.enabled = False
    _ = right.new_condition.variable_value(quantity=size, variable=step.variable, comparison=_LARGER_OR_EQUAL)
    show(begins, HELD_SECONDS)
    show(right, HELD_SECONDS - size)
    _ = begins.new_effect.activate_trigger(trigger_id=right.trigger_id)
    for lost in breaks:
        _ = lost.new_effect.deactivate_trigger(trigger_id=right.trigger_id)
        if CLEAR_TIMER_WORKS:
            _ = lost.new_effect.clear_timer(timer=number)
        else:
            show(lost, 1)
