"""Attacks that come more often must not become smaller: every town pays for as much of them as before.

The owner of the Luwians, 2026-12-28: "Attacks are small". With shorter pauses their wood paid for two ships of five.
"""

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.army_defaults import with_army
from ror_missions.economy import settle, short
from ror_missions.gatherers import FARM_WOOD
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.originals import Player
from ror_missions.settings import MINUTE, SHARES, Settings, all_settings, numbers, presses

TOWNS = [
    (mission, number)
    for mission, players in all_settings().items()
    for number, his in players.items()
    if presses(his) and (his.get("attack") or "landing" in his)
]


def _his(mission: str, number: str) -> tuple[Player, Settings]:
    return load(MISSIONS[mission]).players[int(number) - 1], all_settings()[mission][number]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_no_attack_shrinks_for_coming_more_often(mission: str, number: str) -> None:
    player, his = _his(mission, number)
    settled = with_army(settle(player, his), player)
    for level in SHARES:
        assert not short(player, settled, level), level


def test_the_luwians_get_the_villagers_or_the_pause_for_their_ships() -> None:
    player, his = _his("glory-of-greece-5", "2")
    assert "wood" in short(player, with_army(his, player), "hard")
    assert (
        settle(player, his).get("paid", {}).get("hard", {}).get("villagers", 0)
        > numbers("hard", his)["gl-villagers-wanted"]
    )


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_no_pause_is_longer_than_that_of_the_sheet_and_nobody_gets_fewer_villagers(mission: str, number: str) -> None:
    player, his = _his(mission, number)
    settled = with_army(settle(player, his), player)
    for level, share in SHARES.items():
        sheet = his.get("attack", {}).get("pause", 5) * share.minutes
        own = his.get("levels", {}).get(level, {}).get("pause", sheet)
        assert numbers(level, settled)["gl-pause"] <= own * MINUTE + 1, level
        villagers = numbers(level, with_army(his, player))["gl-villagers-wanted"]
        assert numbers(level, settled)["gl-villagers-wanted"] >= villagers, level


def test_food_gatherers_get_farms_when_the_wild_food_is_gone() -> None:
    """The sum counts every gatherer of food. With Farms for a third of the villagers, most of them stood idle."""
    text = script_for(load(MISSIONS["ascent-of-egypt-12"]), "ascent-of-egypt-12", 2)
    (farms,) = (rule for rule in rules(text) if "gl-farms g:< gl-farms-fed" in rule)
    assert "(dropsite-min-distance food < 1)" in farms
    assert f"(wood-amount >= {FARM_WOOD})" in farms
    assert "(up-modify-goal gl-farms-fed s:* sn-food-gatherer-percentage)" in text


def test_who_does_not_press_keeps_his_farms() -> None:
    assert "gl-farms-fed" not in script_for(load(MISSIONS["ascent-of-egypt-7"]), "ascent-of-egypt-7", 3)
