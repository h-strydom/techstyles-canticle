"""The check of a map finds what is wrong with it."""

from dataclasses import replace

import pytest

from crucible.field import GATES, NOBODY, Field, Kind, Thing
from crucible.maps import make
from crucible.maps.check import problems

FIELD = make.make(make.Spec(1))
WALLED = make.make(make.Spec(1, dials={"start": "stone"}))


def _without(field: Field, *kinds: Kind) -> Field:
    return replace(field, things=tuple(t for t in field.things if t.kind not in kinds))


def _with(field: Field, *things: Thing) -> Field:
    return replace(field, things=field.things + things)


def _found(field: Field, part: str) -> bool:
    return any(part in problem for problem in problems(field))


@pytest.mark.parametrize(
    ("kind", "name"), [(Kind.GOLD, "gold mines"), (Kind.STONE, "stone mines"), (Kind.TREE, "trees")]
)
def test_a_missing_resource_is_found(kind: Kind, name: str) -> None:
    assert _found(_without(FIELD, kind), name)


def test_missing_food_is_found() -> None:
    assert _found(_without(FIELD, Kind.SHEEP, Kind.DEER, Kind.BOAR, Kind.BERRIES), "food")


def test_a_wall_of_trees_across_the_map_leaves_no_way() -> None:
    one, other = FIELD.start(1), FIELD.start(2)
    along_x = abs(one.x - other.x) > abs(one.y - other.y)
    free = FIELD.blocked()
    wall = tuple(
        Thing(Kind.TREE, x + 0.5, y + 0.5, NOBODY)
        for n in range(FIELD.size)
        for x, y in [(60, n) if along_x else (n, 60)]
        if (x, y) not in free
    )
    assert _found(_with(_without(FIELD, Kind.SHEEP, Kind.DEER, Kind.BOAR), *wall), "no way on foot")


def test_a_start_that_is_shut_in_has_no_room() -> None:
    town = FIELD.start(1)
    taken = FIELD.blocked()
    ring = tuple(
        Thing(Kind.STONE, x + 0.5, y + 0.5)
        for dx in range(-5, 5)
        for dy in range(-5, 5)
        for x, y in [(int(town.x) + dx, int(town.y) + dy)]
        if max(abs(dx + 0.5), abs(dy + 0.5)) > 3 and (x, y) not in taken
    )
    assert _found(
        _with(_without(FIELD, Kind.SHEEP, Kind.DEER, Kind.BOAR, Kind.VILLAGER, Kind.SCOUT), *ring),
        "free tiles around the start",
    )


def test_players_close_to_each_other_are_found() -> None:
    things = (Thing(Kind.TOWN_CENTER, 20, 20, 1), Thing(Kind.TOWN_CENTER, 30, 20, 2))
    assert _found(Field(120, things), "less than 55 tiles apart")


def test_a_resource_further_for_one_player_is_found() -> None:
    start = FIELD.start(1)
    kept = tuple(t for t in FIELD.things if t.kind is not Kind.STONE or abs(t.x - start.x) + abs(t.y - start.y) > 30)
    found = problems(replace(FIELD, things=kept))
    assert any("nearest stone" in problem or "stone mines" in problem for problem in found)


def test_objects_on_each_other_in_water_or_outside_are_found() -> None:
    town = FIELD.start(1)
    assert _found(_with(FIELD, Thing(Kind.GOLD, town.x + 0.5, town.y + 0.5)), "on another object")
    assert _found(_with(FIELD, Thing(Kind.SHEEP, town.x + 0.5, town.y + 0.5)), "inside an object")
    assert _found(_with(FIELD, Thing(Kind.TREE, 130.5, 3.5)), "outside the map")
    wet = bytearray(FIELD.ground)
    wet[int(town.y) * FIELD.size + int(town.x)] = 7
    assert _found(replace(FIELD, ground=bytes(wet)), "stands in water")


def test_a_cliff_of_two_steps_is_found() -> None:
    steep = bytearray(FIELD.size * FIELD.size)
    steep[500] = 2
    assert _found(replace(FIELD, heights=bytes(steep)), "more than one step")


def test_a_hole_in_a_wall_is_found() -> None:
    assert _found(_without(WALLED, *GATES), "has a hole")


def test_a_map_without_towns_is_refused() -> None:
    assert _found(Field(120, ()), "Town Center")
