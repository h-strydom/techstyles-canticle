"""Keeps two allies from seeing what the other sees.

By the game's data for Return of Rome, only Writing shares sight: it sets resource 50. The owner saw it shared without
that, and how this comes about we do not know. So a trigger takes it away in both ways that there are, and the game has
to show that this holds (tries.md).
"""

from ror_missions.changes import unshared
from scenarios.library import Scenario, new_trigger

INVISIBLE = 2  # A state of visibility.
SHARES_SIGHT = 50  # The resource that Writing sets.
SET = 1  # The operation of a trigger.


def part(scenario: Scenario, one: int, other: int) -> None:
    """Write the trigger that stops the shared sight of two players."""
    trigger = new_trigger(scenario, f"players {one} and {other} do not share what they see")
    _ = trigger.new_condition.timer(timer=1)
    for source, target in ((one, other), (other, one)):
        _ = trigger.new_effect.set_player_visibility(
            source_player=source, target_player=target, visibility_state=INVISIBLE
        )
        _ = trigger.new_effect.modify_resource(
            quantity=0, tribute_list=SHARES_SIGHT, source_player=source, operation=SET
        )


def part_all(scenario: Scenario, mission: str) -> None:
    for one, other in unshared(mission):
        part(scenario, one, other)
