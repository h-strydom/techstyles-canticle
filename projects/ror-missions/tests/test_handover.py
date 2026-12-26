"""Buildings of nobody that the person is meant to get: a trigger hands them over, with their people."""

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.camps import BUILDINGS, CAPTURED, NATURE, gaia
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.names import object_name
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
BUILT = ("reign-of-the-hittites", "ascent-of-egypt", "glory-of-greece")
CRETE, RAID, IONIA = "glory-of-greece-3", "reign-of-the-hittites-2", "glory-of-greece-5"


def _handed(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    original = MISSIONS[mission]
    scenario, ids = laid_out(original, mission)
    end(scenario, original, ids, mission, Comfort())
    found = [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(effect.effect_type == EffectId.CHANGE_OWNERSHIP for effect in trigger.effects)
    ]
    return scenario, ids, found


def _given(triggers: list[Trigger]) -> set[int]:
    return {number for trigger in triggers for effect in trigger.effects for number in effect.selected_object_ids}


@pytest.mark.parametrize("mission", [name for name in MISSIONS if name.startswith(BUILT)])
def test_only_the_missions_with_a_town_of_nobody_hand_one_over(mission: str) -> None:
    _, _, triggers = _handed(mission)
    assert len(triggers) == {CRETE: 1, RAID: 3, IONIA: 1}.get(mission, 0)


@pytest.mark.parametrize("mission", [CRETE, RAID, IONIA])
def test_the_person_gets_every_building_of_nobody_and_nothing_else_of_nature(mission: str) -> None:
    _, ids, triggers = _handed(mission)
    neutral = MISSIONS[mission].neutral
    given = _given(triggers)
    assert {ids[thing.id] for thing in neutral if object_name(thing.kind) in BUILDINGS} <= given
    assert given <= {ids[thing.id] for thing in gaia(neutral)[0]}
    names = {object_name(thing.kind) for thing in neutral if ids.get(thing.id) in given}
    assert not names & (NATURE | CAPTURED)


def test_the_town_of_crete_comes_whole() -> None:
    """Its villagers, soldiers, Priests and walls come with it."""
    _, ids, triggers = _handed(CRETE)
    town = [thing for thing in gaia(MISSIONS[CRETE].neutral)[0] if thing.x < 40 and thing.y > 94]
    assert {ids[thing.id] for thing in town} == _given(triggers)
    assert {"Town Center", "Villager", "Priest", "Fortified Wall"} <= {object_name(thing.kind) for thing in town}


@pytest.mark.parametrize("mission", [CRETE, RAID, IONIA])
def test_it_waits_for_the_person_to_come_near(mission: str) -> None:
    """It goes only from nobody to the person, and no thing of his stands near enough at the start."""
    _, _, triggers = _handed(mission)
    mine = MISSIONS[mission].players[0].objects
    for trigger in triggers:
        (near,) = trigger.conditions
        assert (near.source_player, near.quantity) == (1, 1)
        assert not [
            thing
            for thing in mine
            if near.area_x1 <= int(thing.x) <= near.area_x2 and near.area_y1 <= int(thing.y) <= near.area_y2
        ]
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
