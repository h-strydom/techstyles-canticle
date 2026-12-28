"""Colonization of Ionia: the owner saw both enemies take 15 minutes to get going, and small attacks of the Luwians."""

import math

import pytest

from ror_missions.comfort import switched_on
from ror_missions.conversion import new_object
from ror_missions.grid import on_grid
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object
from ror_missions.reach import footprint
from ror_missions.settings import all_settings, numbers

MISSION = "glory-of-greece-5"
ORIGINAL = next(load(mission) for mission in all_missions(KEPT) if short_name(mission) == MISSION)
BUILT = wanted(ORIGINAL, MISSION, switched_on())
THEIRS = (2, 3)  # The Luwians and the Aegean Pirates.
WATER = {1, 22}


def _added(number: int) -> list[Object]:
    before = {thing.id for thing in ORIGINAL.players[number - 1].objects}
    return [thing for thing in BUILT.players[number - 1].objects if thing.id not in before]


def _tiles(thing: Object) -> set[tuple[int, int]]:
    """Give the tiles that a building or a villager takes."""
    kind = new_object(thing.kind)
    half = footprint(kind) or ((1.5, 1.5) if object_name(thing.kind) == "Farm" else (0.5, 0.5))
    x, y = on_grid(kind, thing.x, thing.y)
    return {
        (i, j)
        for i in range(math.floor(x - half[0]), math.ceil(x + half[0]))
        for j in range(math.floor(y - half[1]), math.ceil(y + half[1]))
    }


@pytest.mark.parametrize("number", THEIRS)
def test_he_starts_with_villagers_who_have_work(number: int) -> None:
    names = [object_name(thing.kind) for thing in _added(number)]
    assert names.count("Villager") == 8  # From eight on his script builds Farms.
    assert (names.count("Storage Pit"), names.count("Granary"), names.count("Farm")) == (1, 1, 3)


def test_what_is_added_stands_on_free_ground() -> None:
    added = [thing for number in THEIRS for thing in _added(number)]
    others = [*BUILT.neutral, *(thing for player in BUILT.players for thing in player.objects)]
    taken = set[tuple[int, int]]()
    for thing in others:
        name = object_name(thing.kind)
        if thing not in added and (footprint_of := _solid(thing, name)):
            taken |= footprint_of
    for thing in added:
        tiles = _tiles(thing)
        assert not tiles & taken, (object_name(thing.kind), thing.x, thing.y)
        assert not {BUILT.terrain[y * BUILT.width + x] for x, y in tiles} & WATER
        taken |= tiles


def _solid(thing: Object, name: str) -> set[tuple[int, int]]:
    """Give the tiles of what fills its place. Soldiers may stand up and walk away, and shrubs block nothing."""
    try:
        kind = new_object(thing.kind)
    except KeyError:
        return set()
    return _tiles(thing) if footprint(kind) or name == "Farm" else set()


@pytest.mark.parametrize(("level", "first", "largest"), [("standard", 1, 3), ("moderate", 2, 5), ("hard", 3, 7)])
def test_the_ships_of_the_luwians_come_in_larger_numbers(level: str, first: int, largest: int) -> None:
    values = numbers(level, all_settings()[MISSION]["2"])
    assert (values["gl-wave-size"], values["gl-largest"]) == (first, largest)
