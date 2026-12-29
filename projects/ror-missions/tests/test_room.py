"""Whoever trains has room for one more person at the start: 4 for each House and Town Center, and what we add.

Nineveh had 111 people and room for 108, so its one villager built its Wonder and no second one could be trained.
"""

from collections import defaultdict
from functools import cache

import pytest
from mission_reading import ended

from ror_missions.army_defaults import with_army
from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.comfort import Comfort
from ror_missions.conversion import left_out
from ror_missions.economy import settle
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.settings import SHARES, all_settings, numbers

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
ROOM = 4  # The resource of a trigger: room for people.
TRAINERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if his.get("trains") or his.get("town", {}).get("villagers")
]


@pytest.mark.parametrize(("mission", "number"), TRAINERS)
def test_whoever_trains_starts_with_room_for_one_more(mission: str, number: int) -> None:
    original = load(MISSIONS[mission])
    things = wanted(original, mission, Comfort()).players[number - 1].objects
    names = [object_name(thing.kind) for thing in things if not left_out(thing.kind)]
    people = sum(name not in BUILDINGS | WALLS | SCENERY | CAPTURED for name in names)
    room = 4 * sum(name in ("House", "Town Center") for name in names)
    scenario, _ = ended(mission, original)
    added = sum(
        effect.quantity
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.tribute_list == ROOM and effect.source_player == number
    )
    assert room + added > people


# Who gets room, and how much. A change here changes how large an army can get.
GIVEN = {
    ("ascent-of-egypt-7", 4): 17,
    ("ascent-of-egypt-8", 2): 8,  # Three Houses that we add hold the rest (#4287).
    ("ascent-of-egypt-9", 2): 17,
    ("ascent-of-egypt-11", 2): 28,
    ("ave-caesar-1", 2): 29,
    ("ave-caesar-1", 4): 15,
    ("ave-caesar-2", 2): 25,
    ("ave-caesar-2", 3): 12,
    ("ave-caesar-4", 3): 11,
    ("enemies-of-rome-1", 4): 13,
    ("enemies-of-rome-3", 2): 183,  # Crassus grows no larger on Hard (`most`).
    ("reign-of-the-hittites-2", 2): 2,
    ("reign-of-the-hittites-3", 2): 27,
    ("the-rise-of-rome-4", 3): 8,
    ("the-rise-of-rome-6", 4): 19,
    ("voices-of-babylon-8", 2): 12,
    # Towns without land for their Houses (`crowded`): room for all that they want.
    ("ascent-of-egypt-10", 2): 100,
    ("ascent-of-egypt-12", 2): 140,
    ("glory-of-greece-3", 3): 27,
    ("voices-of-babylon-2", 3): 65,
    ("reign-of-the-hittites-3", 3): 104,
}
ADD = 2  # The operation of a trigger. Another one would set the room, and take away that of his Houses.
MOST = 200  # The population limit of every player.


@cache
def _given() -> dict[tuple[str, int], list[tuple[bool, int, int]]]:
    """Give for each who gets room whether the trigger repeats, what its effect does and how much it gives."""
    found: dict[tuple[str, int], list[tuple[bool, int, int]]] = defaultdict(list)
    for mission in all_settings():
        scenario, _ = ended(mission, load(MISSIONS[mission]))
        for trigger in scenario.trigger_manager.triggers:
            for effect in trigger.effects:
                if effect.tribute_list == ROOM:
                    who = mission, effect.source_player
                    found[who].append((bool(trigger.looping), effect.operation, int(effect.quantity)))
    return dict(found)


def test_these_and_nobody_else_get_this_much_room_once_and_on_top() -> None:
    assert _given() == {who: [(False, ADD, amount)] for who, amount in GIVEN.items()}


@pytest.mark.parametrize(("mission", "number"), GIVEN)
def test_nobody_gets_room_beyond_the_limit(mission: str, number: int) -> None:
    """Some hold more than that in Houses of their own, and they get nothing."""
    things = wanted(load(MISSIONS[mission]), mission, Comfort()).players[number - 1].objects
    buildings = sum(object_name(thing.kind) in ("House", "Town Center") for thing in things)
    assert 4 * buildings + sum(amount for _, _, amount in _given()[mission, number]) <= MOST


def test_nineveh_has_two_villagers_side_by_side_from_the_start() -> None:
    """The owner saw two go to the Wonder at once."""
    name = "voices-of-babylon-8"
    theirs = wanted(load(MISSIONS[name]), name, Comfort()).players[1].objects
    one, two = (thing for thing in theirs if object_name(thing.kind) == "Villager")
    assert max(abs(one.x - two.x), abs(one.y - two.y)) <= 1


# Towns that stopped training although they were rich. Where no tenth House finds a place, the room ends (F-0049).
CROWDED = [
    ("ascent-of-egypt-10", 2),
    ("ascent-of-egypt-12", 2),
    ("glory-of-greece-3", 3),
    ("voices-of-babylon-2", 3),
    ("reign-of-the-hittites-3", 3),
]


@pytest.mark.parametrize(("mission", "number"), CROWDED)
def test_a_town_without_land_for_houses_has_room_for_all_it_wants(mission: str, number: int) -> None:
    """Seen in Naval Warfare: 1712 food unused and 16 of 40 villagers from minute 9 to 17."""
    original = load(MISSIONS[mission])
    player = wanted(original, mission, Comfort()).players[number - 1]
    names = [object_name(thing.kind) for thing in player.objects if not left_out(thing.kind)]
    people = sum(name not in BUILDINGS | WALLS | SCENERY | CAPTURED for name in names)
    his = with_army(all_settings()[mission][str(number)], player)
    most = max(sum(v for name, v in numbers(level, his).items() if name.startswith("gl-wanted-")) for level in SHARES)
    villagers = max(numbers(level, his)["gl-villagers-wanted"] for level in SHARES)
    added = sum(amount for _, _, amount in _given().get((mission, number), []))
    assert 4 * sum(name in ("House", "Town Center") for name in names) + added >= people + villagers + most


LANDLESS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if his.get("town", {}).get("crowded")
]


@pytest.mark.parametrize(("mission", "number"), LANDLESS)
def test_a_town_without_land_has_room_for_all_that_its_script_wants(mission: str, number: int) -> None:
    """Egypt 10 on Hard stood at 74 of 74 with 900 wood: the script wanted 40 villagers, and the room was for 33."""
    original = load(MISSIONS[mission])
    player = wanted(original, mission, Comfort()).players[number - 1]
    names = [object_name(thing.kind) for thing in player.objects if not left_out(thing.kind)]
    people = sum(name not in BUILDINGS | WALLS | SCENERY | CAPTURED for name in names)
    room = 4 * sum(name in ("House", "Town Center") for name in names)
    his = settle(player, all_settings()[mission][str(number)])
    for level in SHARES:
        found = numbers(level, with_army(his, player))
        soldiers = sum(value for name, value in found.items() if name.startswith("gl-wanted-"))
        wants = found["gl-villagers-wanted"] + soldiers
        ((_, _, added),) = _given()[mission, number]
        assert room + added >= min(MOST, people + wants), level


def test_a_town_without_land_has_room_for_what_its_buildings_add() -> None:
    """Egypt 10 on Hard was full again with 1955 wood unspent, and the next wave had 4 ships for 7 (#4326)."""
    original = load(MISSIONS["ascent-of-egypt-10"])
    player = wanted(original, "ascent-of-egypt-10", Comfort()).players[1]
    found = numbers("hard", with_army(settle(player, all_settings()["ascent-of-egypt-10"]["2"]), player))
    transports = found["gl-wanted-1"]
    ships = found["gl-wanted-2"] + found["gl-largest"]  # Scout Ships: the sheet's, and those of one wave out.
    grown = sum(found[f"gl-wanted-{place}"] for place in (3, 4))  # Bowmen and Clubmen.
    ((_, _, added),) = _given()["ascent-of-egypt-10", 2]
    standing = 5  # Four Houses and the Town Center.
    assert 4 * standing + added >= min(MOST, found["gl-villagers-wanted"] + transports + ships + grown * 5 // 2)
