"""Buildings of nobody that the person is meant to get: a trigger hands them over, with their people."""

from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.camps import BUILDINGS, CAPTURED, NATURE, gaia
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.names import object_name
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
CRETE = "glory-of-greece-3"
# The missions with a camp of nobody that has a building, and how many such camps each has.
CAMPS = {
    **{CRETE: 1, "reign-of-the-hittites-2": 3, "glory-of-greece-5": 1},
    **{"voices-of-babylon-2": 1, "voices-of-babylon-5": 1, "voices-of-babylon-6": 4},
    **{"yamato-1": 1, "yamato-3": 2, "yamato-6": 1, "the-rise-of-rome-4": 3, "ave-caesar-1": 1},
    **{"imperium-romanum-2": 8, "imperium-romanum-3": 2},
}
NEAR = 4


def _made(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    original = MISSIONS[mission]
    scenario, ids = laid_out(original, mission)
    _ = end(scenario, original, ids, mission, Comfort())
    found = [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(effect.effect_type == EffectId.CHANGE_OWNERSHIP for effect in trigger.effects)
    ]
    return scenario, ids, found


_camp = cache(_made)


def _handed(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    """Share the missions that several tests read. All of them together would take more than 1 GB."""
    return _camp(mission) if mission in CAMPS else _made(mission)


def _areas(trigger: Trigger) -> list[set[tuple[int, int]]]:
    """Give the tiles of each area that a trigger looks at."""
    return [
        {(x, y) for x in range(each.area_x1, each.area_x2 + 1) for y in range(each.area_y1, each.area_y2 + 1)}
        for each in trigger.conditions
        if each.condition_type == ConditionId.OBJECTS_IN_AREA
    ]


def _given(triggers: list[Trigger]) -> set[int]:
    return {number for trigger in triggers for effect in trigger.effects for number in effect.selected_object_ids}


@pytest.mark.parametrize("mission", MISSIONS)
def test_only_the_missions_with_a_camp_of_nobody_hand_one_over(mission: str) -> None:
    _, _, triggers = _handed(mission)
    assert len(triggers) == CAMPS.get(mission, 0)


@pytest.mark.parametrize("mission", CAMPS)
def test_the_person_gets_every_building_of_nobody_and_nothing_else_of_nature(mission: str) -> None:
    _, ids, triggers = _handed(mission)
    neutral = MISSIONS[mission].neutral
    given = _given(triggers)
    assert {ids[thing.id] for thing in neutral if object_name(thing.kind) in BUILDINGS} <= given
    assert given <= {ids[thing.id] for thing in gaia(neutral)[0]}
    assert sum(len(effect.selected_object_ids) for trigger in triggers for effect in trigger.effects) == len(given)
    names = {object_name(thing.kind) for thing in neutral if ids.get(thing.id) in given}
    assert not names & (NATURE | CAPTURED)


@pytest.mark.parametrize("mission", CAMPS)
def test_a_camp_comes_from_4_tiles_beside_each_of_its_things_and_from_no_farther(mission: str) -> None:
    """One rectangle round the camp of Crete gave it from 17 tiles away, before the person had found it."""
    _, ids, triggers = _handed(mission)
    original = MISSIONS[mission]
    places = {ids[thing.id]: (int(thing.x), int(thing.y)) for thing in original.neutral if thing.id in ids}
    for trigger in triggers:
        (effect,) = trigger.effects
        camp = [places[number] for number in effect.selected_object_ids]
        seen = {tile for area in _areas(trigger) for tile in area}
        farthest = max(min(max(abs(x - a), abs(y - b)) for a, b in camp) for x, y in seen)
        assert farthest == NEAR
        on_map = range(original.width)
        near = {
            (a + x, b + y)
            for a, b in camp
            for x in range(-NEAR, NEAR + 1)
            for y in range(-NEAR, NEAR + 1)
            if a + x in on_map and b + y in on_map
        }
        assert seen == near
        assert len(_areas(trigger)) <= 16


def test_the_town_of_crete_comes_whole() -> None:
    """Its villagers, soldiers, Priests and walls come with it."""
    _, ids, triggers = _handed(CRETE)
    town = [thing for thing in gaia(MISSIONS[CRETE].neutral)[0] if thing.x < 40 and thing.y > 94]
    assert {ids[thing.id] for thing in town} == _given(triggers)
    assert {"Town Center", "Villager", "Priest", "Fortified Wall"} <= {object_name(thing.kind) for thing in town}


@pytest.mark.parametrize("mission", CAMPS)
def test_it_waits_for_the_person_to_come_near(mission: str) -> None:
    """It goes only from nobody to the person, and no thing of his stands near enough at the start."""
    _, _, triggers = _handed(mission)
    mine = MISSIONS[mission].players[0].objects
    for trigger in triggers:
        kinds = [each.condition_type for each in trigger.conditions]
        assert kinds[::2] == [ConditionId.OBJECTS_IN_AREA] * len(kinds[::2])
        assert kinds[1::2] == [ConditionId.OR] * len(kinds[1::2])
        assert {(each.source_player, each.quantity) for each in trigger.conditions[::2]} == {(1, 1)}
        assert not {(int(thing.x), int(thing.y)) for thing in mine} & set().union(*_areas(trigger))
        assert [(effect.source_player, effect.target_player) for effect in trigger.effects] == [(0, 1)]


def test_the_town_center_of_crete_is_one_that_the_pelasgians_wait_for() -> None:
    scenario, _, triggers = _handed(CRETE)
    given = _given(triggers)
    (center,) = (
        each for each in scenario.unit_manager.units[0] if each.reference_id in given and each.unit_const == 109
    )
    waited = {
        condition.object_list
        for trigger in scenario.trigger_manager.triggers
        if any(effect.ai_script_goal == 12 for effect in trigger.effects)
        for condition in trigger.conditions
    }
    assert center.unit_const in waited
