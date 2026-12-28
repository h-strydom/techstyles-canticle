"""Says the opposite of a condition, so that the game does it.

"Own fewer objects than 0" means that the player has none. With the flag "inverted" the game reads it as if the flag
were not there (F-0050). So the opposite is said without the flag: the player has one. For other kinds the flag is all
that we have (research/findings/F-0050 says which of them were seen to work).
"""

from ror_missions.cursor import UnreadableError
from scenarios.library import OWN_FEWER_OBJECTS, OWN_OBJECTS, Scenario, Trigger


def turn_around(trigger: Trigger, place: int = 0) -> None:
    """Let one condition of a trigger hold when it did not."""
    condition = trigger.conditions[place]
    plain = condition.inverted != 1
    # "Own fewer" holds up to its number, and "own" from its number on.
    if plain and condition.condition_type == OWN_FEWER_OBJECTS:
        condition.condition_type, condition.quantity = OWN_OBJECTS, condition.quantity + 1
    elif plain and condition.condition_type == OWN_OBJECTS:
        condition.condition_type, condition.quantity = OWN_FEWER_OBJECTS, condition.quantity - 1
    else:
        condition.inverted = int(plain)


def refuse_unheeded(scenario: Scenario) -> None:
    """Let no mission say what the game does not do. The suite may, because it asks about it.

    Raises:
        UnreadableError: a trigger says "own fewer" with the flag "inverted".
    """
    for trigger in scenario.trigger_manager.triggers:
        for condition in trigger.conditions:
            if condition.condition_type == OWN_FEWER_OBJECTS and condition.inverted == 1:
                raise UnreadableError(
                    f"{trigger.name}: write own objects in place of own fewer with the flag (F-0050)."
                )
