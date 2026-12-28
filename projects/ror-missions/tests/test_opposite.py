"""The opposite of "has none" is said as "has one", without the flag that the game does not heed (F-0050)."""

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.opposite import turn_around
from scenarios.library import blank, new_trigger


def test_none_and_one_are_said_without_the_flag() -> None:
    scenario = blank()
    trigger = new_trigger(scenario, "has none")
    _ = trigger.new_condition.own_fewer_objects(quantity=0, object_list=50, source_player=2)
    turn_around(trigger)
    (condition,) = trigger.conditions
    assert (condition.condition_type, condition.quantity) == (ConditionId.OWN_OBJECTS, 1)
    assert (condition.object_list, condition.source_player, condition.inverted == 1) == (50, 2, False)
    turn_around(trigger)
    assert (condition.condition_type, condition.quantity) == (ConditionId.OWN_FEWER_OBJECTS, 0)
