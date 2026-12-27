"""The towns of The Rise of Rome and The First Punic War: what they build again, and what they keep wood for."""

import pytest
from campaign import Campaign

from ror_missions import settings
from ror_missions.names import object_name

CAMPAIGNS = {name: Campaign(name) for name in ("the-rise-of-rome", "the-first-punic-war")}
# The buildings that train each kind, and those that must stand before one of them can be built.
MADE_IN = {
    "Barracks": {"Clubman", "Short Swordsman", "Slinger"},
    "Archery Range": {"Improved Bowman"},
    "Stable": {"Scout", "Cavalry", "Camel Rider", "War Elephant"},
    "Academy": {"Hoplite"},
    "Siege Workshop": {"Stone Thrower", "Ballista"},
    "Dock": {"Scout Ship", "Light Transport"},
}
NEEDS = {"Archery Range": "Barracks", "Stable": "Barracks", "Academy": "Stable", "Siege Workshop": "Archery Range"}
TOWNS = [
    (mission, int(number))
    for mission, players in settings.all_settings().items()
    if mission.rpartition("-")[0] in CAMPAIGNS
    for number, his in players.items()
    if "town" in his
]


def _his(mission: str, number: int) -> settings.Settings:
    return settings.all_settings()[mission][str(number)]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_a_town_builds_again_what_trains_its_men_and_ships(mission: str, number: int) -> None:
    """A general opponent rebuilds what it loses (rules/README.md)."""
    his = _his(mission, number)
    trains = set(his.get("trains", {}))
    needed = {building for building, kinds in MADE_IN.items() if kinds & trains}
    while more := {NEEDS[building] for building in needed if building in NEEDS} - needed:
        needed |= more
    assert needed <= set(his.get("town", {}).get("builds", {}))


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_whoever_wants_farms_has_a_market(mission: str, number: int) -> None:
    campaign, _, place = mission.rpartition("-")
    player = CAMPAIGNS[campaign].missions[place].players[number - 1]
    standing = {object_name(thing.kind) for thing in player.objects}
    assert "Market" in standing | set(_his(mission, number).get("town", {}).get("builds", {}))
