"""Switches off a unit of a player once more by a trigger.

The unit is off in the player's options already, like a building. That options do it for a unit was never seen in the
game, and that this trigger does was (F-0009).
"""

from ror_missions.changes import goes_without
from ror_missions.conversion import switched
from scenarios.library import Scenario, new_trigger


def keep_off(scenario: Scenario, mission: str) -> None:
    for player, names in goes_without(mission).items():
        for unit in switched(tuple(names), "units"):
            trigger = new_trigger(scenario, f"player {player} never gets the unit {unit}")
            _ = trigger.new_effect.enable_disable_object(object_list_unit_id=unit, source_player=int(player), enabled=0)
