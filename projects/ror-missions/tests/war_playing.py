"""Plays the war triggers of a built mission for one moment, such as "a man of yours stands here"."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass, field

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.condition import (  # pyright: ignore[reportMissingTypeStubs] it has none
    Condition,
)

from ror_missions.goals import ENEMY
from scenarios.library import Trigger

YOU = 1


@dataclass(frozen=True)
class Moment:
    stances: Mapping[tuple[int, int], int]  # Who, and towards whom.
    taken: Collection[int] = ()  # The objects of others that are yours now.
    men: Collection[tuple[float, float, int]] = field(default=())  # Yours: x, y and class.


def declares(trigger: Trigger) -> set[tuple[int, int]]:
    return {
        (effect.source_player, effect.target_player)
        for effect in trigger.effects
        if effect.effect_type == EffectId.CHANGE_DIPLOMACY and effect.diplomacy == ENEMY
    }


def wars(triggers: tuple[Trigger, ...], moment: Moment) -> set[int]:
    """Give those with whom war begins, with the triggers in their order, and one switched off by another silent."""
    by_number = {trigger.trigger_id: trigger for trigger in triggers}
    off = {trigger.trigger_id for trigger in triggers if not trigger.enabled}
    found = set[int]()
    for trigger in (*triggers, *triggers):  # Twice, as the game looks again a second later.
        if trigger.trigger_id in off or not declares(trigger):
            continue
        if not all(_true(condition, moment) for condition in trigger.conditions):
            continue
        found |= {other for one, other in declares(trigger) if one == YOU}
        off.add(trigger.trigger_id)
        for effect in trigger.effects:
            if effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
                off.add(by_number[effect.trigger_id].trigger_id)
    return found


def _true(condition: Condition, moment: Moment) -> bool:
    match condition.condition_type:
        case ConditionId.TIMER:
            return True
        case ConditionId.DIPLOMACY_STATE:
            seen = moment.stances[condition.source_player, condition.target_player]
            return (seen == condition.quantity) != (condition.inverted == 1)
        case ConditionId.CAPTURE_OBJECT:
            return condition.unit_object in moment.taken
        case ConditionId.OBJECTS_IN_AREA:
            return any(
                condition.area_x1 <= x <= condition.area_x2
                and condition.area_y1 <= y <= condition.area_y2
                and group == condition.object_group
                for x, y, group in moment.men
            )
        case ConditionId.DESTROY_OBJECT | ConditionId.AI_SIGNAL:
            return False
        case other:
            raise AssertionError(f"A war trigger asks for something that this test does not know: {other}")
