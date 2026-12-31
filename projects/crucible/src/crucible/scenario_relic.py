"""A Relic of an achievement, put into the player's first finished Monastery.

No command of the script does this. The trigger effect "create garrisoned object" puts a unit inside buildings that
the player has; whether the game takes a Relic that way was not yet seen. So the battle gives it only once a match
has shown it (`achievements/data/achievements.json`).
"""

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import (  # pyright: ignore[reportMissingTypeStubs] it has none
    ObjectState,
    Operation,
)

from crucible.battle import Battle
from crucible.field import YOU
from scenarios.library import Scenario, new_trigger

EFFECT = "relic_in_monastery"
GIVEN = 255  # the trigger variable that the report reads, far above those of defeats, Kings and sites


def put(scenario: Scenario, unit: int, name: str) -> None:
    """Add the trigger that puts `unit` into your Monastery, once, when the first one stands."""
    trigger = new_trigger(scenario, name)
    _ = trigger.new_condition.objects_in_area(
        quantity=1,
        object_list=BuildingInfo.MONASTERY.ID,
        source_player=YOU,
        area_x1=0,
        area_y1=0,
        area_x2=scenario.map_manager.map_size - 1,
        area_y2=scenario.map_manager.map_size - 1,
        object_state=ObjectState.ALIVE,
    )
    _ = trigger.new_effect.create_garrisoned_object(
        source_player=YOU,
        object_list_unit_id=BuildingInfo.MONASTERY.ID,
        object_list_unit_id_2=unit,
        max_units_affected=1,
    )
    _ = trigger.new_effect.change_variable(quantity=1, operation=Operation.SET, variable=GIVEN)


def add(scenario: Scenario, battle: Battle) -> None:
    """Give the Relic of the battle, if it has one."""
    if any(each.do == EFFECT for each in battle.players[0].effects):
        put(scenario, OtherInfo.RELIC.ID, "Crucible: a Relic in your first Monastery")
