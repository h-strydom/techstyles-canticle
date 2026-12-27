"""The Conquest of Crete: the purple town had one villager and no economy (the owner, 2026-12-27).

No berries grow near it and its gazelles are far, so it lives from farms. The model is what its villagers need, by the
prices of the data and the incomes that the other models assume.
"""

import math
from collections import Counter

import pytest
from mission_reading import ended, rules

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings, numbers, rome_id

MISSION = "glory-of-greece-3"
ORIGINAL = next(load(each) for each in all_missions(KEPT) if short_name(each) == MISSION)
SCOUTS = 4  # The Minoan Scouts, who are shown purple.
VILLAGER = 50  # Food.
RESEARCH = 140  # Food of Improved Bow.
FOR_FARMS = 8  # Villagers, before the script builds its first farm.
TOWN, NEAR = (10, 43), 15  # His Town Center, and how far its guard stands from it.
SOLDIERS = frozenset({"Improved Bowman", "Short Swordsman"})


def _his():
    return all_settings()[MISSION].get(str(SCOUTS), {})


def _food() -> int:
    return ORIGINAL.players[SCOUTS - 1].food + _his().get("town", {}).get("food", 0)


def test_no_food_grows_near_the_purple_town() -> None:
    near = [thing for thing in ORIGINAL.neutral if math.dist((thing.x, thing.y), TOWN) <= 30]
    assert not [thing for thing in near if object_name(thing.kind) in {"Berry Bush", "Gazelle"}]


@pytest.mark.parametrize("level", SHARES)
def test_the_purple_town_can_begin_and_does_not_stall(level: str) -> None:
    """It pays for every villager up to the first farm, with what it starts with, also after its research."""
    wanted = numbers(level, _his())["gl-villagers-wanted"]
    assert wanted >= FOR_FARMS
    have = ORIGINAL.players[SCOUTS - 1].objects
    villagers = sum(object_name(thing.kind) == "Villager" for thing in have)
    assert _food() >= (FOR_FARMS - villagers) * VILLAGER + RESEARCH


def test_only_the_guard_of_the_purple_town_is_replaced() -> None:
    """As many as stand near it now, the same on every level. A post that falls stays gone."""
    his = _his()
    assert "attack" not in his
    assert "trains" not in his
    assert his.get("helps", 25) <= 12  # Never two posts together.
    there = ORIGINAL.players[SCOUTS - 1].objects
    near = Counter(object_name(thing.kind) for thing in there if math.dist((thing.x, thing.y), TOWN) <= NEAR)
    guard = his.get("guard", {})
    assert guard == {name: count for name, count in near.items() if name in SOLDIERS}
    assert sum(guard.values()) <= 12
    text = script_for(ORIGINAL, MISSION, SCOUTS)
    assert any("(train villager-male)" in rule for rule in rules(text))
    for name, count in guard.items():
        (trains,) = (rule for rule in rules(text) if f"(train {rome_id(name)})" in rule)
        assert f"(up-compare-goal gl-found < {count})" in trains  # A number of the script, not one of a level.
        assert f"(up-pending-objects c: {rome_id(name)} < 1)" in trains
    assert f"(up-filter-distance c: -1 c: {NEAR})" in text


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
