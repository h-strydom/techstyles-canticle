"""Reads the scripts and triggers of Voices of Babylon: who waits for a war, who lands, who guards, and the Wonder."""

from functools import cache

import pytest
from mission_reading import campaign_missions, ended, land_of, piece_at, rules, sending

from ror_missions import changes, settings
from ror_missions.changes import on_top_of
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.reach import Ground, pieces
from ror_missions.settings import numbers, rome_id
from scenarios.library import Scenario

CAMPAIGN = "voices-of-babylon"
BEACH = 2  # The ground of the original.
MISSIONS = campaign_missions(CAMPAIGN)
LANDINGS = [
    (name.rpartition("-")[2], int(number))
    for name, players in settings.all_settings().items()
    if name.startswith(CAMPAIGN)
    for number, his in players.items()
    if "landing" in his
]


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], f"{CAMPAIGN}-{mission}", number)


@cache
def _ended(mission: str) -> tuple[Scenario, dict[int, int]]:
    return ended(f"{CAMPAIGN}-{mission}", MISSIONS[mission])


def test_everybody_with_a_wish_has_settings() -> None:
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"1": [2, 3], "2": [2, 3, 4], "3": [4], "4": [2], "7": [2, 3], "8": [2, 3]}


@pytest.mark.parametrize(("mission", "guards"), [("3", [3]), ("5", [2, 3, 4]), ("6", [2, 3, 4, 5]), ("8", [4])])
def test_guards_stand_at_their_places(mission: str, guards: list[int]) -> None:
    assert changes.guards(f"{CAMPAIGN}-{mission}") == guards
    scenario, _ = _ended(mission)
    told = [each for each in scenario.trigger_manager.triggers if each.name.endswith("stands guard")]
    assert [each.effects[0].source_player for each in told] == guards


def test_the_sumerians_come_by_themselves_and_sooner_when_you_begin() -> None:
    text = _script("1", 2)
    assert "(set-signal 2)" in text
    assert "(event-detected trigger 32)" in text
    assert "(up-modify-goal gl-next-wave g:min gl-soon)" in text
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-1"]["2"]) for level in settings.SHARES]
    assert [each["gl-war-latest"] for each in levels] == [450, 300, 225]
    assert levels[1]["gl-wave-size"] == 1  # A single Axeman comes first.
    scenario, _ = _ended("1")
    (told,) = sending(scenario, 32)
    assert [each.source_player for each in told.conditions if each.source_player > 0] == [1]


def test_the_akkadians_attack_only_after_you_begin_the_war() -> None:
    text = _script("1", 3)
    (leaves,) = (rule for rule in rules(text) if "up-create-group" in rule)
    assert "(goal gl-begin 1)" in leaves
    (hears,) = (rule for rule in rules(text) if "(event-detected trigger 33)" in rule)
    assert "(up-modify-goal gl-next-wave g:+ gl-first)" in hears
    assert "(set-signal 3)" not in text  # That one would begin the war by itself.
    scenario, _ = _ended("1")
    assert len(sending(scenario, 33)) == 1


def test_the_elba_raiders_go_for_who_takes_their_artifact() -> None:
    scenario, ids = _ended("2")
    (taken,) = (each for each in scenario.trigger_manager.triggers if "hears that you have the Artifact" in each.name)
    original = MISSIONS["2"]
    first = original.players[1].objects[0]
    theirs = min(
        (thing for thing in original.neutral if object_name(thing.kind) == "Artifact"),
        key=lambda thing: (thing.x - first.x) ** 2 + (thing.y - first.y) ** 2,
    )
    assert (int(theirs.x), int(theirs.y)) == (54, 38)
    assert [each.unit_object for each in taken.conditions] == [ids[theirs.id]]
    assert "(goal gl-called 1)" in _script("2", 2)


@pytest.mark.parametrize(("mission", "number"), LANDINGS)
def test_whoever_lands_has_a_ship_and_a_beach_beside_his_water(mission: str, number: int) -> None:
    original = MISSIONS[mission]
    his = settings.all_settings()[f"{CAMPAIGN}-{mission}"][str(number)]
    assert "Light Transport" in his.get("trains", {})
    x, y = his.get("landing", {}).get("beach", [0, 0])
    width = original.width
    assert original.terrain[y * width + x] == BEACH
    things = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    ground = Ground("original", width, original.terrain, [(each.kind, each.x, each.y) for each in things])
    sea = pieces(ground, "ship")
    largest = max({number for number in sea if number >= 0}, key=sea.count)
    assert largest in {sea[(y + down) * width + x + right] for right, down in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    text = _script(mission, number)
    assert f"(set-goal gl-beach-x {x})" in text
    assert "(up-modify-goal gl-landing-at g:= gl-landing-starts)" in text


def test_warships_go_with_the_transports_where_the_rules_say_so() -> None:
    for mission, number in (("4", 2), ("7", 3)):
        assert "up-find-local c: 922 c: 10" in _script(mission, number)
    assert "up-find-local c: 922 c: 10" not in _script("2", 4)


def test_nineveh_begins_one_wonder_at_its_place_with_two_builders() -> None:
    text = _script("8", 2)
    assert "(set-strategic-number sn-cap-civilian-builders 2)" in text
    assert "(set-goal gl-monument-x 97)" in text
    assert "(set-goal gl-monument-y 32)" in text
    (builds,) = (rule for rule in rules(text) if "up-build 3 0 c: 276" in rule)
    assert "(up-compare-goal gl-wonders < 1)" in builds
    (done,) = (rule for rule in rules(text) if "(up-compare-goal gl-wonders >= 1)" in rule)
    assert "(disable-self)" in done  # When the player destroys it, no second one comes.
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-8"]["2"]) for level in settings.SHARES]
    assert [each["gl-monument-at"] for each in levels] == [900, 600, 450]
    scenario, _ = _ended("8")
    (gift,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("first villagers"))
    assert [(each.source_player, each.quantity) for each in gift.effects] == [(2, 200)]


def test_the_wonder_has_room_where_nineveh_begins_it() -> None:
    original = MISSIONS["8"]
    plan = settings.all_settings()[f"{CAMPAIGN}-8"]["2"].get("town", {}).get("monument", {})
    things = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    ground = Ground("original", original.width, original.terrain, [(each.kind, each.x, each.y) for each in things])
    land = pieces(ground, "foot")
    around = range(-2, 3)
    under = {land[(plan["y"] + down) * original.width + plan["x"] + right] for right in around for down in around}
    assert len(under) == 1
    assert -1 not in under


def test_the_hittite_army_waits_and_leaves_your_islands_alone() -> None:
    text = _script("3", 4)
    searches = [rule for rule in rules(text) if "up-find-remote c: 904 c: 40" in rule]
    assert searches
    assert all("up-remove-objects 2 44 < 45" in rule for rule in searches)
    (leaves,) = (rule for rule in rules(text) if "up-create-group" in rule)
    assert "(up-compare-goal gl-found-others > 0)" in leaves
    assert "(set-goal gl-camp-x 99)" in text


def _his(mission: str, number: int) -> settings.Settings:
    return settings.all_settings()[f"{CAMPAIGN}-{mission}"][str(number)]


def test_nineveh_replaces_the_ships_that_you_sink() -> None:
    """Its four Docks and 2500 wood stood idle, so its fleet came once and was gone."""
    assert f"(train {rome_id('Scout Ship')})" in _script("8", 2)


def test_nineveh_keeps_the_wood_of_its_wonder_when_it_builds_ships() -> None:
    trains = [rule for rule in rules(_script("8", 2)) if f"(train {rome_id('Scout Ship')})" in rule]
    assert trains
    kept = "or (building-type-count-total 276 >= 1) (wood-amount >= 1135)"
    assert all(kept in rule for rule in trains)


@pytest.mark.parametrize(("mission", "number"), [("1", 2), ("1", 3)])
def test_the_towns_of_holy_man_look_for_you_where_you_may_have_settled(mission: str, number: int) -> None:
    """You start with a Priest and settle far from him. A wave went to his corner and found nobody."""
    original = MISSIONS[mission]
    tour = _his(mission, number).get("attack", {}).get("tour", [])
    priest = original.players[0].objects[0]
    akkad = original.players[2].objects[0]
    assert [int(priest.x), int(priest.y)] in tour
    assert any(max(abs(x - akkad.x), abs(y - akkad.y)) <= 16 for x, y in tour)
    land = land_of(original)
    town = original.players[number - 1].objects[0]
    assert {piece_at(original, land, x, y) for x, y in tour} == {piece_at(original, land, town.x, town.y)}


# The buildings that train each kind, and the Market in front of a Farm.
MADE_IN = {
    "Barracks": ("Clubman",),
    "Archery Range": ("Bowman", "Chariot Archer"),
    "Stable": ("Cavalry", "Chariot"),
    "Academy": ("Hoplite",),
    "Siege Workshop": ("Stone Thrower",),
    "Temple": ("Priest",),
}
TOWNS = [("1", 2), ("1", 3), ("2", 3), ("2", 4), ("3", 4), ("4", 2), ("7", 2), ("7", 3), ("8", 3)]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_a_town_builds_again_what_trains_its_soldiers(mission: str, number: int) -> None:
    """A general opponent rebuilds what it loses (rules/README.md)."""
    his = _his(mission, number)
    builds = his.get("town", {}).get("builds", {})
    needed = {building for building, kinds in MADE_IN.items() if set(kinds) & set(his.get("trains", {}))}
    assert needed <= set(builds)


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_whoever_wants_farms_has_a_market(mission: str, number: int) -> None:
    """The Akkadians wanted farms and had no Market, so they lived from berries and gazelles alone."""
    his = _his(mission, number)
    standing = {object_name(thing.kind) for thing in MISSIONS[mission].players[number - 1].objects}
    assert "Market" in standing | set(his.get("town", {}).get("builds", {}))


def test_the_great_hunt_starts_at_your_soldiers_and_not_at_a_flag() -> None:
    """The camera takes the first thing of yours, which was a flag about 100 tiles from your eight soldiers."""
    mission = MISSIONS["5"]
    first, *_ = on_top_of(mission, f"{CAMPAIGN}-5").players[0].objects
    assert object_name(first.kind) == "Composite Bowman"


def test_the_caravan_is_lost_with_your_last_unit_although_a_camp_is_yours() -> None:
    """The buildings that a camp of nobody gives you would keep you in the game."""
    scenario, _ = _ended("6")
    found = [each for each in scenario.trigger_manager.triggers if "you have no unit left" in each.name]
    assert found
    conditions = found[0].conditions
    assert {each.source_player for each in conditions} == {1}
    assert {each.object_type for each in conditions} >= {3, 4}  # Civilians and soldiers.
