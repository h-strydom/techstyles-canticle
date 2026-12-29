"""The towns of The Rise of Rome and The First Punic War: what they build again, and what they keep wood for."""

import pytest
from campaign import Campaign, rules_of
from wood_model import transport_ready

from ror_missions import objectives, settings
from ror_missions.army_defaults import with_army
from ror_missions.names import object_name
from ror_missions.settings import numbers, rome_id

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
    # What stood before such a building at the start is needed to build it again.
    campaign, _, place = mission.rpartition("-")
    standing = {object_name(thing.kind) for thing in CAMPAIGNS[campaign].missions[place].players[number - 1].objects}
    while more := {NEEDS[each] for each in needed if NEEDS.get(each) in standing} - needed:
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
    his = with_army(_his("the-rise-of-rome-2", 2), CAMPAIGNS["the-rise-of-rome"].missions["2"].players[1])
    place = list(his.get("trains", {})).index("Light Transport") + 1
    assert text.index(f"(defconst gl-count-{place} ") < text.index(f"(up-compare-goal gl-count-{place} >= 1)")


@pytest.mark.parametrize("level", settings.SHARES)
@pytest.mark.parametrize(("mission", "number"), [("the-first-punic-war-2", 2), ("the-first-punic-war-3", 3)])
def test_the_first_transport_is_there_for_the_first_landing(mission: str, number: int, level: str) -> None:
    """His Market and farms came first, so the landing of Tunis would have come late."""
    campaign, _, place = mission.rpartition("-")
    ours = CAMPAIGNS[campaign]
    player, his = ours.missions[place].players[number - 1], _his(mission, number)
    ready = transport_ready(player, his, level, ours.script(place, number))
    assert ready <= numbers(level, his)["gl-landing-starts"], ready


def test_the_ballistas_of_tunis_leave_the_transport_its_wood() -> None:
    text = CAMPAIGNS["the-first-punic-war"].script("3", 3)
    siege = [rule for rule in rules_of(text) if f"(train {rome_id('Ballista')})" in rule]
    assert siege
    assert all("(wood-amount >= 300)" in rule for rule in siege)


@pytest.mark.parametrize("number", [4, 5])
def test_nobody_builds_a_barracks_that_he_never_had(number: int) -> None:
    """Neither the Campanians nor the Etruscans have one at the start, and none of their soldiers comes from one."""
    assert "Barracks" not in _his("the-rise-of-rome-1", number).get("town", {}).get("builds", {})
