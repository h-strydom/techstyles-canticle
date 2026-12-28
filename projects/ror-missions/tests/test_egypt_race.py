"""Farming: Lower Egypt starts stronger (#4287), and must not win its race to 2000 food sooner for it."""

import copy

import pytest
from race_model import minute_of_the_food

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.settings import SHARES, Settings, all_settings

MISSION = "ascent-of-egypt-6"
ORIGINAL = next(load(mission) for mission in all_missions(KEPT) if short_name(mission) == MISSION)


def _start(player: Player, his: Settings) -> dict[str, int]:
    names = [object_name(thing.kind) for thing in player.objects]
    return {
        "food": player.food + his.get("town", {}).get("food", 0),
        "wood": player.wood + his.get("town", {}).get("wood", 0),
        "villagers": names.count("Villager"),
        "farms": names.count("Farm"),
        "markets": names.count("Market"),
        "soldiers": names.count("Axeman") + names.count("Clubman"),
    }


@pytest.mark.parametrize("level", SHARES)
def test_he_has_his_food_no_sooner_than_with_the_old_start(level: str) -> None:
    his = all_settings()[MISSION]["2"]
    old = copy.deepcopy(his)  # As on a38f749, before the trigger gave him wood.
    del old.get("town", {})["wood"]
    now = minute_of_the_food(his, level, _start(wanted(ORIGINAL, MISSION, switched_on()).players[1], his))
    before = minute_of_the_food(old, level, _start(ORIGINAL.players[1], old))
    assert abs(now - before) <= 1
