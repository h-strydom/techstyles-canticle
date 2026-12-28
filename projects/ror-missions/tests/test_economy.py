"""Attacks that come more often must not become smaller: every town pays for as much of them as before.

The owner of the Luwians, 2026-12-28: "Attacks are small". With shorter pauses their wood paid for two ships of five.
"""

import pytest
from mission_reading import MISSIONS

from ror_missions.army_defaults import with_army
from ror_missions.economy import settle, short
from ror_missions.kept import load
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
