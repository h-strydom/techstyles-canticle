"""Adds triggers that switch technologies off, and on again."""

from collections.abc import Collection
from pathlib import Path

from scenarios.library import new_trigger, opened, saved


class TargetExistsError(Exception):
    """The file to write is there already. It may be the only copy of somebody's scenario."""


def switch_off_and_on(base: Path, target: Path, technologies: Collection[int], seconds: int) -> None:
    """Save a copy of a scenario in which player 1 loses the technologies at the start and gets them back later.

    Raises:
        TargetExistsError: there is a file with the name of the copy, such as the scenario itself.
        UnreadableError: the library cannot read the scenario.
    """
    if target.resolve() == base.resolve():
        raise TargetExistsError(f"{target} is the scenario itself. Give the copy another name.")
    if target.exists():
        raise TargetExistsError(f"{target} exists already. Give the copy another name.")
    scenario = opened(base)
    off = new_trigger(scenario, "Off")
    on = new_trigger(scenario, "On")
    _ = on.new_condition.timer(timer=seconds)
    for technology in technologies:
        _ = off.new_effect.enable_disable_technology(source_player=1, technology=technology, enabled=0)
        _ = on.new_effect.enable_disable_technology(source_player=1, technology=technology, enabled=1)
    saved(scenario, target)
