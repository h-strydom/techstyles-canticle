"""Puts the pieces of the players into a scenario."""

from collections.abc import Mapping, Sequence

from crucible.give.commands import Command
from crucible.give.script import script
from scenarios.library import Scenario


def add(
    scenario: Scenario,
    gifts: Mapping[int, Sequence[Command]],
    starts: Mapping[int, tuple[int, int]],
    at_second: int = 0,
) -> None:
    """Add the script that gives them. The scenario needs its trigger for scripts already."""
    if any(gifts.values()):
        scenario.xs_manager.add_script(xs_string=script(gifts, starts, at_second))
