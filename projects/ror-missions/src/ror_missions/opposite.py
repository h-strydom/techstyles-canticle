"""Says the opposite of a condition, so that the game does it.

"Own fewer objects than 0" means that the player has none. With the flag "inverted" the game reads it as if the flag
were not there (F-0050). So the opposite is said without the flag: the player has one. For other kinds the flag is all
that we have (research/findings/F-0050 says which of them were seen to work).
"""

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none

from scenarios.library import Trigger


def turn_around(trigger: Trigger, place: int = 0) -> None:
    """Let one condition of a trigger hold when it did not."""
    condition = trigger.conditions[place]
    plain = condition.inverted != 1
    # "Own fewer" holds up to its number, and "own" from its number on.
    if plain and condition.condition_type == ConditionId.OWN_FEWER_OBJECTS:
        condition.condition_type, condition.quantity = ConditionId.OWN_OBJECTS, condition.quantity + 1
    elif plain and condition.condition_type == ConditionId.OWN_OBJECTS:
        condition.condition_type, condition.quantity = ConditionId.OWN_FEWER_OBJECTS, condition.quantity - 1
    else:
        condition.inverted = int(plain)
