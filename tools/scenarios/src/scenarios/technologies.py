"""Adds triggers that switch technologies off, and on again."""

from collections.abc import Collection
from pathlib import Path

from scenarios.library import new_trigger, opened, saved


def switch_off_and_on(base: Path, target: Path, technologies: Collection[int], seconds: int) -> None:
    """Save a copy of a scenario in which player 1 loses the technologies at the start and gets them back later."""
    scenario = opened(base)
    off = new_trigger(scenario, "Off")
    on = new_trigger(scenario, "On")
    _ = on.new_condition.timer(timer=seconds)
    for technology in technologies:
        _ = off.new_effect.enable_disable_technology(source_player=1, technology=technology, enabled=0)
        _ = on.new_effect.enable_disable_technology(source_player=1, technology=technology, enabled=1)
    saved(scenario, target)
