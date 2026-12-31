"""Takes the trading ships of a beaten enemy who never gives up, so that the game's own rule of defeat is met.

The owner, 2026-12-31: "fishing ships shouldn't keep them in the game if there's no dock". Who gives up sees to it
himself (gives_up.py). Of the others this is for those whose defeat you need, once nothing else of theirs is left.
Houses, walls and towers keep nobody (F-0016).
"""

from ror_missions.conversion import new_object
from ror_missions.gives_up import HELD, TRADERS, every_building, stays
from ror_missions.goals import you
from ror_missions.limits import later_forms
from ror_missions.originals import SWITCHED, Original, Player
from ror_missions.seeing import MILITARY, PRIEST_GROUP
from ror_missions.settings import all_settings, rome_id
from ror_missions.shores import WARSHIPS
from ror_missions.tree import BUILDINGS
from scenarios.library import Scenario, Trigger, new_trigger

VILLAGER_GROUP = 4  # The class of a villager.
DEFEATED, DECLARE_VICTORY = 13, 13  # The condition and the effect.
# By name, because the types of a condition may hold neither.
CARRIERS = ("Light Transport", "Heavy Transport")


def _forms(name: str) -> list[int]:
    first = rome_id(name)
    return [first, *later_forms(first)]


def _trading() -> set[int]:
    return {form for name in TRADERS for form in _forms(name)}


def _has_ships(mission: str, player: Player) -> bool:
    trains = all_settings().get(mission, {}).get(str(player.number), {}).get("trains", {})
    return bool(set(trains) & set(TRADERS)) or any(new_object(each.kind) in _trading() for each in player.objects)


def _victories(scenario: Scenario, winner: int) -> list[Trigger]:
    return [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(e.effect_type == DECLARE_VICTORY and e.source_player == winner for e in trigger.effects)
    ]


def _conquests(scenario: Scenario, person: int) -> list[set[int]]:
    """Give the sets of players whose defeat wins for you, without those that hold a smaller one."""
    found = [
        {each.source_player for each in trigger.conditions}
        for trigger in _victories(scenario, person)
        if all(each.condition_type == DEFEATED for each in trigger.conditions)
    ]
    return [each for each in found if not any(other < each for other in found)]


def _losses(scenario: Scenario, winner: int) -> set[tuple[tuple[int, int, int], ...]]:
    return {
        tuple((each.condition_type, each.unit_object, each.source_player) for each in trigger.conditions)
        for trigger in _victories(scenario, winner)
    }


def _wanted(scenario: Scenario, original: Original, number: int) -> bool:
    """Say whether you need his defeat, and whether it takes from you no way to lose while the match goes on.

    A defeat that is declared as his victory alone may not end the match once he is out (try 109).
    """
    conquests = _conquests(scenario, you(original).number)
    if not any(number in each for each in conquests):
        return False
    others = [_losses(scenario, each.number) for each in original.players[1:] if each.number != number]
    return {number} in conquests or all(any(loss in theirs for theirs in others) for loss in _losses(scenario, number))


def _nothing_else(trigger: Trigger, number: int) -> None:
    kinds = [name for name in BUILDINGS if name != "House"]
    buildings = [form for name in kinds for form in (every_building(name) if name in SWITCHED else _forms(name))]
    ships = [form for name in (*sorted(WARSHIPS), *CARRIERS) for form in _forms(name)]
    held = [new for name in sorted(HELD) for new in _forms(name)]
    for form in dict.fromkeys([*buildings, *ships, *held]):
        _ = trigger.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=number)
    for group in (VILLAGER_GROUP, PRIEST_GROUP):
        _ = trigger.new_condition.own_fewer_objects(quantity=0, object_group=group, source_player=number)
    _ = trigger.new_condition.own_fewer_objects(quantity=0, object_type=MILITARY, source_player=number)


def take_last_ships(scenario: Scenario, original: Original, mission: str) -> None:
    """Write the triggers. Call it after all triggers that end the mission."""
    for player in original.players[1:]:
        number = player.number
        if stays(original, mission, number) is None or not _has_ships(mission, player):
            continue
        if not _wanted(scenario, original, number):
            continue
        trigger = new_trigger(scenario, f"player {number} has only trading ships left, and they go")
        _nothing_else(trigger, number)
        for form in sorted(_trading()):
            _ = trigger.new_effect.remove_object(object_list_unit_id=form, source_player=number)
