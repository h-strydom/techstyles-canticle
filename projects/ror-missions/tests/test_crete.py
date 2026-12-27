"""The Conquest of Crete: the purple town had one villager and no economy (the owner, 2026-12-27).

No berries grow near it and its gazelles are far, so it lives from farms. The model is what its villagers need, by the
prices of the data and the incomes that the other models assume.
"""

import math

import pytest
from mission_reading import ended, rules

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings, numbers

MISSION = "glory-of-greece-3"
ORIGINAL = next(load(each) for each in all_missions(KEPT) if short_name(each) == MISSION)
SCOUTS = 4  # The Minoan Scouts, who are shown purple.
VILLAGER = 50  # Food.
RESEARCH = 140  # Food of Improved Bow.
FOR_FARMS = 8  # Villagers, before the script builds its first farm.


def _his():
    return all_settings()[MISSION].get(str(SCOUTS), {})


def _food() -> int:
    return ORIGINAL.players[SCOUTS - 1].food + _his().get("town", {}).get("food", 0)


def test_no_food_grows_near_the_purple_town() -> None:
    near = [thing for thing in ORIGINAL.neutral if math.dist((thing.x, thing.y), (10, 43)) <= 30]
    assert not [thing for thing in near if object_name(thing.kind) in {"Berry Bush", "Gazelle"}]


@pytest.mark.parametrize("level", SHARES)
def test_the_purple_town_can_begin_and_does_not_stall(level: str) -> None:
    """It pays for every villager up to the first farm, with what it starts with, also after its research."""
    wanted = numbers(level, _his())["gl-villagers-wanted"]
    assert wanted >= FOR_FARMS
    have = ORIGINAL.players[SCOUTS - 1].objects
    villagers = sum(object_name(thing.kind) == "Villager" for thing in have)
    assert _food() >= (FOR_FARMS - villagers) * VILLAGER + RESEARCH


def test_the_purple_posts_stay_and_only_their_losses_are_replaced() -> None:
    his = _his()
    assert "attack" not in his
    assert his.get("helps", 25) <= 12  # Never two posts together.
    there = [object_name(thing.kind) for thing in ORIGINAL.players[SCOUTS - 1].objects]
    for name, count in his.get("trains", {}).items():
        assert count == there.count(name)
    text = script_for(ORIGINAL, MISSION, SCOUTS)
    assert any("(train villager-male)" in rule for rule in rules(text))


def test_the_purple_town_gets_its_food_by_a_trigger() -> None:
    scenario, _ = ended(MISSION, ORIGINAL)
    gift = _his().get("town", {}).get("food", 0)
    given = [
        (effect.quantity, effect.source_player)
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if trigger.name == f"player {SCOUTS} has food for his first villagers"
    ]
    assert given == [(gift, SCOUTS)]
