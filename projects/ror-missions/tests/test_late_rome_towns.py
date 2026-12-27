"""The towns of Ave Caesar, Imperium Romanum and Enemies of Rome."""

import pytest
from campaign import Campaign, rules_of
from wood_model import transport_ready

from ror_missions import settings
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.settings import numbers, rome_id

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


@pytest.mark.parametrize(
    ("mission", "number"), [("ave-caesar-1", 3), ("imperium-romanum-1", 4), ("imperium-romanum-4", 2)]
)
def test_whoever_lands_keeps_wood_for_his_transport(mission: str, number: int) -> None:
    """A warship costs less than a transport, so the Docks would spend the wood first."""
    campaign, _, place = mission.rpartition("-")
    text = CAMPAIGNS[campaign].script(place, number)
    ship = "War Galley" if "War Galley" in _his(mission, number).get("trains", {}) else "Scout Ship"
    ships = [rule for rule in rules_of(text) if f"(train {rome_id(ship)})" in rule]
    assert ships
    assert all("(wood-amount >= 300)" in rule for rule in ships)


@pytest.mark.parametrize("level", settings.SHARES)
@pytest.mark.parametrize(
    ("mission", "number"), [("imperium-romanum-1", 2), ("imperium-romanum-1", 4), ("imperium-romanum-4", 2)]
)
def test_the_first_transport_is_there_for_the_first_landing(mission: str, number: int, level: str) -> None:
    """Those who start without one. By arithmetic with wood in it (wood_model.py)."""
    campaign, _, place = mission.rpartition("-")
    ours = CAMPAIGNS[campaign]
    player, his = ours.missions[place].players[number - 1], _his(mission, number)
    ready = transport_ready(player, his, level, ours.script(place, number))
    assert ready <= numbers(level, his)["gl-landing-starts"], ready


@pytest.mark.parametrize("level", settings.SHARES)
def test_crassus_replaces_what_he_loses_and_never_has_more_than_at_the_start(level: str) -> None:
    """His sheet has him replace losses. On Hard he trained 19 soldiers beyond his start army."""
    found = numbers(level, _his("enemies-of-rome-3", 2))
    assert found["gl-wanted-1"] <= 45  # Legions count as swordsmen.
    assert found["gl-wanted-2"] <= 11  # Heavy Cavalry and Cataphracts count as cavalry.


def test_cassivellaunus_knows_the_broad_sword_from_the_start() -> None:
    """His 16 Broad Swordsmen stand there. A gift makes sure that a lost one does not come back as a Short one."""
    triggers = CAMPAIGNS["ave-caesar"].ended("2").trigger_manager.triggers
    gives = [
        trigger
        for trigger in triggers
        if any(effect.technology == 65 and effect.source_player == 3 for effect in trigger.effects)
    ]
    assert gives
    starts = {effect.trigger_id for trigger in triggers for effect in trigger.effects if effect.effect_type == 8}
    assert {trigger.trigger_id for trigger in gives} <= starts
