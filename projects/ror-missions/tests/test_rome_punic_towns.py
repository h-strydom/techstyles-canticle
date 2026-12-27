"""The towns of The Rise of Rome and The First Punic War: what they build again, and what they keep wood for."""

import pytest
from campaign import Campaign, rules_of

from ror_missions import objectives, settings
from ror_missions.names import object_name
from ror_missions.settings import rome_id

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
# Those who land with a transport that their Docks train.
LANDERS = [("the-rise-of-rome-2", 2), ("the-first-punic-war-2", 2), ("the-first-punic-war-3", 3)]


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


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_whoever_lands_can_replace_the_transport_and_keeps_wood_for_it(mission: str, number: int) -> None:
    """A warship costs less than a transport, so the Docks spent the wood before there was enough for one."""
    campaign, _, place = mission.rpartition("-")
    assert _his(mission, number).get("trains", {}).get("Light Transport") == 1
    text = CAMPAIGNS[campaign].script(place, number)
    ships = [rule for rule in rules_of(text) if f"(train {rome_id('Scout Ship')})" in rule]
    assert ships
    assert all("(wood-amount >= 300)" in rule for rule in ships)


def test_mylae_counts_the_other_way_to_win() -> None:
    goal = objectives.table()["the-first-punic-war-2"]["goals"][1]
    assert goal.get("count") == ["Enemies defeated"]
    assert goal.get("says", "").format("<x>/2").startswith("<x>/2 ")


def test_pyrrhus_names_the_count_of_his_transport_before_his_warships_wait_for_it() -> None:
    """Return of Rome refuses a whole script that reads a name before it stands there."""
    text = CAMPAIGNS["the-rise-of-rome"].script("2", 2)
    place = list(_his("the-rise-of-rome-2", 2).get("trains", {})).index("Light Transport") + 1
    assert text.index(f"(defconst gl-count-{place} ") < text.index(f"(up-compare-goal gl-count-{place} >= 1)")
