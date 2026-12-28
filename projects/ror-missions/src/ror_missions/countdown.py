"""Shows on the screen the counter of the game while somebody holds what wins, with the time that is left.

The line in the objectives that stood here before was no counter to the owner: "Standard wonder counter [...] not
there" (2026-12-28). The effect Display Timer shows its own box under the objectives and counts by itself, seen in
Return of Rome (tries.md). Its years last 5 seconds, so the 1000 seconds are shown as seconds.
"""

from ror_missions.originals import Player
from scenarios.library import Scenario, Trigger

HELD_SECONDS = 1000  # 2000 years: https://ageofempires.fandom.com/wiki/Wonder_(Age_of_Empires)
_DISPLAY_TIMER = 37  # The effect in a trigger.
_IN_SECONDS = 2  # A unit of the timer.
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
    scenario: Scenario, player: Player, what: str, triggers: tuple[Trigger, list[Trigger]], *, mine: bool
) -> None:
    """Count down while he holds it. The triggers are: he has it, and each with which he lost it."""
    begins, breaks = triggers
    number = _unused(scenario)
    name = player.name.replace("\u00a0", " ")
    _ = begins.new_effect.display_timer(
        display_time=HELD_SECONDS,
        time_unit=_IN_SECONDS,
        timer=number,
        reset_timer=1,
        message=f"{YOURS if mine else THEIRS}{name} holds {what}: %d seconds left",
    )
    for lost in breaks:
        _ = lost.new_effect.clear_timer(timer=number)
