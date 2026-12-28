"""Soldiers at home stand in a few groups with room, and not around the building that trained them (#4284).

The owner, 2026-12-28, with a picture: about thirty soldiers in a ring around one building. "Standing army doesn't
budge for villagers."
"""

import math

import pytest
from mission_reading import MISSIONS
from test_guards_home import called_to

from ror_missions.guards_home import home_posts
from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.rally import AWAY, GATHERED, MOST, places
from ror_missions.settings import all_settings
from ror_missions.shores import MAKERS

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
    found = places(original, original.players[number - 1])
    assert len(found) <= MOST
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    for place in found:
        for thing in everything:
            if away := AWAY.get(object_name(thing.kind)):
                assert math.dist(place, (thing.x, thing.y)) >= away, (place, object_name(thing.kind))
        assert all(math.dist(place, (t.x, t.y)) >= 5 for t in everything if object_name(t.kind) in MAKERS), place
    posts = home_posts(original.players[number - 1], found)
    assert len(posts) <= 30
    assert posts[len(posts) - len(found) :] == found


def test_nearly_every_town_has_a_place() -> None:
    without = [
        (mission, number)
        for mission, number in TOWNS
        for original in [load(MISSIONS[mission])]
        for player in [original.players[number - 1]]
        if any(object_name(thing.kind) in MAKERS for thing in player.objects) and not places(original, player)
    ]
    assert without == [("glory-of-greece-6", 3)]  # His Stable stands in a wood: he gathers beside it, as before.
    assert GATHERED >= 5  # Sixty men fit.
