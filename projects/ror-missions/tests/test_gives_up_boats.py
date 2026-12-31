"""Fishing and trade ships keep nobody in the game whose Dock is gone (#4429).

The owner: "fishing ships shouldn't keep them in the game if there's no dock". Whoever has a villager stays for him, so
the ships count only for who has a Dock. The rules of a script run on the model of test_gives_up.py.
"""

import pytest
from test_gives_up import (  # pyright: ignore[reportPrivateUsage] the model of what he has
    AT_ONCE,
    TOWN_AND_BARRACKS,
    _gone_after,
    _lost,
    _Player,
    _script,
)

from ror_missions.settings import rome_id

FISHING_BOAT = str(rome_id("Fishing Boat"))
DOCKS = (45, 47, 51, 133)  # One for each age.
TRAINS_BOATS = ("glory-of-greece-5", 3)  # Fishing Boat stands among those whom his script trains.


def test_without_a_dock_his_fishing_ships_are_nobody() -> None:
    after = _gone_after(_lost(buildings=TOWN_AND_BARRACKS, units={FISHING_BOAT: 3}))
    assert after is not None
    assert after <= AT_ONCE


@pytest.mark.parametrize("dock", DOCKS)
def test_with_a_dock_of_any_age_they_keep_him(dock: int) -> None:
    buildings = TOWN_AND_BARRACKS | {str(dock): 1}
    assert _gone_after(_lost(buildings=buildings, units={FISHING_BOAT: 3})) is None


def test_who_trains_fishing_ships_is_not_held_to_have_soldiers_in_them() -> None:
    played = _Player(units={FISHING_BOAT: 3})
    played.run(_script(*TRAINS_BOATS), 900)
    assert played.gone_at is not None
