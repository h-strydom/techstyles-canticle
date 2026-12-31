"""The maps of ways to an ally who shows you nothing (sight_ways.py): each is played once, so it must be as it says."""

from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import unshared
from ror_missions.sight_rows import RowMap, built
from ror_missions.sight_ways import MAPS, save
from scenarios.library import Scenario, opened

SIGHT = {EffectId.SET_PLAYER_VISIBILITY, EffectId.MODIFY_RESOURCE}


def _named(name: str) -> RowMap:
    (found,) = (each for each in MAPS if each.name == name)
    return found


def _touched(scenario: Scenario) -> list[int]:
    triggers = scenario.trigger_manager.triggers
    return [each.effect_type for trigger in triggers for each in trigger.effects if each.effect_type in SIGHT]


@pytest.mark.parametrize("rows", MAPS, ids=[each.name for each in MAPS])
def test_every_way_has_a_player_of_its_name_with_a_house_and_his_stances(rows: RowMap) -> None:
    scenario = built(rows)
    for number, way in enumerate(rows.ways, start=2):
        player = scenario.player_manager.players[number]
        assert player.tribe_name == way.name
        assert any(each.unit_const == 70 for each in scenario.unit_manager.get_player_units(number))
        assert (scenario.player_manager.players[1].diplomacy or [])[number - 1] == way.yours
        assert (player.diplomacy or [])[0] == way.his


def test_each_effect_on_sight_has_a_map_of_its_own() -> None:
    assert not _touched(built(_named("plain")))
    assert not _touched(built(_named("iron")))
    assert set(_touched(built(_named("visibility")))) == {EffectId.SET_PLAYER_VISIBILITY}
    assert set(_touched(built(_named("your-50")))) == {EffectId.MODIFY_RESOURCE}
    assert set(_touched(built(_named("his-50")))) == {EffectId.MODIFY_RESOURCE}


def test_capture_is_there_without_the_trigger_that_parts_the_sight(tmp_path: Path) -> None:
    capture = opened(save(tmp_path)[-1])
    parting = [
        trigger
        for trigger in capture.trigger_manager.triggers
        if any(each.tribute_list == unshared.SHARES_SIGHT for each in trigger.effects)
    ]
    assert [bool(trigger.enabled) for trigger in parting] == [False]
