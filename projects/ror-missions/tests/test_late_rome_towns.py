"""The towns of Ave Caesar, Imperium Romanum and Enemies of Rome."""

import pytest
from campaign import Campaign

from ror_missions import settings
from ror_missions.names import object_name
from ror_missions.originals import Player

CAMPAIGNS = {name: Campaign(name) for name in ("ave-caesar", "imperium-romanum", "enemies-of-rome")}
# The buildings that train each kind, and what stands before one of them can be built.
MADE_IN = {
    "Barracks": {"Clubman", "Short Swordsman", "Slinger"},
    "Archery Range": {"Bowman", "Horse Archer", "Chariot Archer"},
    "Stable": {"Cavalry", "Chariot"},
    "Academy": {"Hoplite"},
    "Siege Workshop": {"Stone Thrower", "Ballista"},
    "Temple": {"Priest"},
    "Dock": {"Scout Ship", "War Galley", "Light Transport"},
}
NEEDS = {"Archery Range": "Barracks", "Stable": "Barracks", "Academy": "Stable", "Siege Workshop": "Archery Range"}
TOWNS = [
    (mission, int(number))
    for mission, players in settings.all_settings().items()
    if mission.rpartition("-")[0] in CAMPAIGNS
    for number, his in players.items()
    if "town" in his
]
FARMERS = [town for town in TOWNS if town != ("enemies-of-rome-3", 3)]  # The slaves start with 135 farms.


def _his(mission: str, number: int) -> settings.Settings:
    return settings.all_settings()[mission][str(number)]


def _player(mission: str, number: int) -> Player:
    campaign, _, place = mission.rpartition("-")
    return CAMPAIGNS[campaign].missions[place].players[number - 1]


def _standing(mission: str, number: int) -> set[str]:
    return {object_name(thing.kind) for thing in _player(mission, number).objects}


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_a_town_builds_again_what_trains_its_men_and_ships(mission: str, number: int) -> None:
    """A general opponent rebuilds what it loses (rules/README.md), as far as its limits allow."""
    his, off = _his(mission, number), set(_player(mission, number).switched_off)
    trains = set(his.get("trains", {}))
    needed = {building for building, kinds in MADE_IN.items() if kinds & trains}
    # What stood before such a building at the start is needed to build it again.
    standing = _standing(mission, number)
    while more := {NEEDS[each] for each in needed if NEEDS.get(each) in standing} - needed:
        needed |= more
    assert needed - off <= set(his.get("town", {}).get("builds", {}))


@pytest.mark.parametrize(("mission", "number"), FARMERS)
def test_whoever_may_have_a_market_has_one_for_his_farms(mission: str, number: int) -> None:
    if {"Market", "Granary"} & set(_player(mission, number).switched_off):
        pytest.skip("he may not build one")
    builds = set(_his(mission, number).get("town", {}).get("builds", {}))
    assert "Market" in _standing(mission, number) | builds
