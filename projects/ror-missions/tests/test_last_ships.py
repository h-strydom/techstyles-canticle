"""The fishing and trade ships of a beaten enemy who never gives up go, so that the game holds him defeated (#4429).

The owner: "fishing ships shouldn't keep them in the game if there's no dock".
"""

from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.seeing import CIVILIAN, MILITARY, PRIEST_GROUP
from ror_missions.settings import rome_id
from scenarios.library import Trigger, blank

VILLAGERS = 4  # The class of a villager.
SHIPS = {11, 13, 15, 17}  # Trade Boat 17 becomes Merchant Ship 11.
# What stands for one thing that he owns: its id, its class and its type.
type Thing = tuple[int, int | None, int]
BOAT: Thing = (13, None, CIVILIAN)
KEEPERS: dict[str, Thing] = {
    "a Dock": (rome_id("Dock"), None, 2),
    "a Dock of the last age": (133, None, 2),
    "a Town Center": (rome_id("Town Center"), None, 2),
    "a Market": (rome_id("Market"), None, 2),
    "a villager": (rome_id("Villager"), VILLAGERS, CIVILIAN),
    "a soldier": (rome_id("Clubman"), None, MILITARY),
    "a Priest": (rome_id("Priest"), PRIEST_GROUP, CIVILIAN),
    "a warship": (rome_id("Scout Ship"), None, MILITARY),
    "a Transport": (rome_id("Light Transport"), None, CIVILIAN),
    "a War Chest": (rome_id("War Chest"), 1, CIVILIAN),
    "Archimedes": (197, PRIEST_GROUP, CIVILIAN),  # Of the Priests' class in the game's data.
}
DONE = [
    ("reign-of-the-hittites-3", 2),
    ("reign-of-the-hittites-3", 3),
    ("the-rise-of-rome-3", 3),
    ("ave-caesar-1", 2),
    ("imperium-romanum-4", 2),
    ("the-first-punic-war-2", 2),
    ("the-first-punic-war-2", 3),
    ("enemies-of-rome-1", 2),
]
# Whose defeat must have come first: without it a way for you to lose would go missing.
AFTER = {("enemies-of-rome-1", 2): {3, 4, 5}}


@cache
def _removals(mission: str) -> dict[int, Trigger]:
    """Give by player the trigger that takes his trading ships."""
    (kept,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    original, comfort, scenario = load(kept), switched_on(), blank()
    made = wanted(original, mission, comfort)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, made, {thing.id: thing.id for thing in things}, mission, comfort)
    return {
        effect.source_player: trigger
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.REMOVE_OBJECT and effect.object_list_unit_id == 13
    }


def _fires(trigger: Trigger, owned: list[Thing]) -> bool:
    def none_of(object_list: int, group: int, kind: int) -> bool:
        return not any(
            (object_list in (-1, thing)) and (group in (-1, its_group)) and (kind in (-1, its_type))
            for thing, its_group, its_type in owned
        )

    return all(
        none_of(each.object_list, each.object_group, each.object_type)
        for each in trigger.conditions
        if each.quantity != -1 and each.timer == -1
    )


def test_these_and_no_others_lose_their_trading_ships() -> None:
    found = [(short_name(each), number) for each in all_missions(KEPT) for number in _removals(short_name(each))]
    assert sorted(found) == sorted(DONE)


@pytest.mark.parametrize(("mission", "number"), DONE)
def test_they_go_only_when_nothing_else_of_his_is_left(mission: str, number: int) -> None:
    trigger = _removals(mission)[number]
    assert trigger.enabled
    defeated = {each.source_player for each in trigger.conditions if each.condition_type == ConditionId.PLAYER_DEFEATED}
    assert defeated == AFTER.get((mission, number), set())
    owners = {
        each.source_player for each in trigger.conditions if each.condition_type != ConditionId.PLAYER_DEFEATED
    } - {-1}
    assert owners == {number}
    assert _fires(trigger, [BOAT])
    assert _fires(trigger, [BOAT, (rome_id("House"), None, 2), (rome_id("Watch Tower"), None, 2)])
    for name, thing in KEEPERS.items():
        assert not _fires(trigger, [BOAT, thing]), name
    assert {effect.object_list_unit_id for effect in trigger.effects} <= SHIPS
    assert {effect.source_player for effect in trigger.effects} == {number}
    assert {effect.effect_type for effect in trigger.effects} == {EffectId.REMOVE_OBJECT}
