"""Soldiers at home stand in a few groups with room, and not around the building that trained them (#4284).

The owner, 2026-12-28, with a picture: about thirty soldiers in a ring around one building. "Standing army doesn't
budge for villagers."
"""

import math
import re
from functools import cache

import pytest
from mission_reading import MISSIONS
from test_guards_home import called_to

from ror_missions.guards_home import THERE, home_posts
from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original, Player
from ror_missions.rally import AWAY, GATHERED, MOST, places
from ror_missions.reach import CLOSED, Ground, pieces
from ror_missions.settings import Settings, all_settings
from ror_missions.shores import MAKERS, boarding

TOWNS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "trains" in his and "follows" not in his.get("attack", {}) and his.get("attack", {}).get("how") != "skirmish"
]
CANAAN = "ascent-of-egypt-12"


def test_who_stands_beside_the_building_that_trained_him_is_called_away() -> None:
    original = load(MISSIONS[CANAAN])
    player = original.players[1]
    (stands,) = [
        thing for thing in player.objects if object_name(thing.kind) == "Archery Range" and (thing.x, thing.y) > (70, 0)
    ]
    beside = (stands.x, stands.y + 2.5)
    posts = called_to(CANAAN, 2, beside)
    assert posts
    assert all(math.dist(post, (stands.x, stands.y)) >= 5 for post in posts)


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_a_place_to_gather_is_away_from_work_and_doors(mission: str, number: int) -> None:
    original = load(MISSIONS[mission])
    found = places(original, original.players[number - 1], all_settings()[mission][str(number)])
    assert len(found) <= MOST
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    for place in found:
        for thing in everything:
            if away := AWAY.get(object_name(thing.kind)):
                assert math.dist(place, (thing.x, thing.y)) >= away / 2, (place, object_name(thing.kind))
        assert all(math.dist(place, (t.x, t.y)) >= 3 for t in everything if object_name(t.kind) in MAKERS), place
    posts = home_posts(original.players[number - 1], found)
    assert len(posts) <= 30
    assert posts[len(posts) - len(found) :] == found


def test_nearly_every_town_has_a_place() -> None:
    """A town whose transport lies far off may have none: its buildings stay posts."""
    without = [
        (mission, number)
        for mission, number in TOWNS
        for original, player, his in [_his(mission, number)]
        if _makers(player) and "landing" not in his and not places(original, player, his)
    ]
    assert not without, without
    assert GATHERED >= 5  # Sixty men fit.


def _his(mission: str, number: int) -> tuple[Original, Player, Settings]:
    original = load(MISSIONS[mission])
    return original, original.players[number - 1], all_settings()[mission][str(number)]


def _makers(player: Player) -> list[tuple[float, float]]:
    return [(thing.x, thing.y) for thing in player.objects if object_name(thing.kind) in MAKERS]


def _posts(mission: str, number: int) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """Give the places with room of an opponent and all his posts, as his script has them."""
    text = _script(mission, number)
    at = r"set-goal gl-back-x (\d+)\)\s+\(set-goal gl-back-y (\d+)"
    posts = {(int(str(found[1])), int(str(found[2]))) for found in re.finditer(at, text)}
    original, player, his = _his(mission, number)
    found = places(original, player, his)
    return found, sorted(posts)


@cache
def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


@pytest.mark.parametrize(("mission", "number"), [each for each in TOWNS if "landing" in _his(*each)[2]])
def test_whoever_lands_waits_where_his_transport_can_take_him(mission: str, number: int) -> None:
    original, player, his = _his(mission, number)
    landing = his.get("landing", {})
    harbour = landing.get("harbour")
    ship = boarding(player, (harbour[0], harbour[1]) if harbour else None)
    for place in places(original, player, his):
        assert ship
        assert math.dist(place, ship) <= landing.get("near", 30) - GATHERED, place


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_a_place_is_reached_on_foot_and_hears_of_an_attack_on_its_building(mission: str, number: int) -> None:
    original, player, his = _his(mission, number)
    attack = his.get("attack", {})
    reach = his.get("helps") or (12 if attack.get("within") else 25)
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    stands = [(thing.kind, thing.x, thing.y) for thing in everything]
    land = pieces(Ground("original", original.width, original.terrain, stands), "foot")
    size = original.width

    def beside(spot: tuple[float, float]) -> set[int]:
        x, y = int(spot[0]), int(spot[1])
        around = [(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3)]
        return {land[j * size + i] for i, j in around if 0 <= i < size and 0 <= j < size} - {CLOSED}

    found, posts = _posts(mission, number)
    makers = _makers(player)
    for place in found:
        near = [maker for maker in makers if math.dist(place, maker) <= reach]
        assert any(beside(maker) & beside(place) for maker in near), place
    stays = attack.get("how") == "skirmish" or "follows" in attack
    for maker in makers if not stays else []:
        covered = any(math.dist(place, maker) <= reach and beside(maker) & beside(place) for place in found)
        assert covered or any(math.dist(post, maker) <= THERE for post in posts), maker


@pytest.mark.parametrize(
    ("mission", "number"), [each for each in TOWNS if "within" in _his(*each)[2].get("attack", {})]
)
def test_whoever_waves_take_only_from_near_home_waits_near_home(mission: str, number: int) -> None:
    original, player, his = _his(mission, number)
    attack = his.get("attack", {})
    around = attack.get("around")
    centres = (
        [(around[0], around[1])]
        if around
        else [(t.x, t.y) for t in player.objects if object_name(t.kind) == "Town Center"]
    )
    for place in places(original, player, his):
        assert min(math.dist(place, each) for each in centres) <= attack.get("within", 0), place


def test_the_canaanites_have_room_near_every_building() -> None:
    original, player, his = _his(CANAAN, 2)
    found = places(original, player, his)
    for maker in ((63.5, 27.5), (86.5, 15.5)):
        assert any(math.dist(place, maker) <= 12 for place in found), maker
