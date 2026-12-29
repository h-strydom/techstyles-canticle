"""Farming: Lower Egypt cannot win by its food any more (#4333).

The owner, 2026-12-29: "just remove that defeat condition". It plays like an enemy with a town, and its farmers farm.
"""

from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings, numbers
from scenarios.library import Trigger

MISSION = "ascent-of-egypt-6"
ORIGINAL = next(load(mission) for mission in all_missions(KEPT) if short_name(mission) == MISSION)
FOOD = 0


@cache
def _triggers() -> list[Trigger]:
    scenario, _ = ended(MISSION, ORIGINAL)
    triggers: list[Trigger] = scenario.trigger_manager.triggers
    return triggers


def test_nothing_asks_for_the_food_of_lower_egypt() -> None:
    asked = [
        trigger.name
        for trigger in _triggers()
        for each in trigger.conditions
        if each.condition_type == ConditionId.ACCUMULATE_ATTRIBUTE and (each.source_player, each.attribute) == (2, FOOD)
    ]
    assert not asked


def test_lower_egypt_wins_by_no_trigger_of_ours_and_you_still_do() -> None:
    winners = {
        each.source_player
        for trigger in _triggers()
        for each in trigger.effects
        if each.effect_type == EffectId.DECLARE_VICTORY
    }
    assert winners == {1}


@pytest.mark.parametrize("level", SHARES)
def test_its_farmers_farm_all_mission_long(level: str) -> None:
    his = all_settings()[MISSION]["2"]
    found = numbers(level, his)
    share = his.get("town", {}).get("gather", [100])[0]
    assert found["gl-farms-wanted"] == found["gl-villagers-wanted"] * share // 100
    script = script_for(ORIGINAL, MISSION, 2)
    assert f"set-strategic-number sn-food-gatherer-percentage {share}" in script
    assert "up-modify-sn sn-food-gatherer" not in script
    assert script.count("set-strategic-number sn-food-gatherer-percentage") == 1
