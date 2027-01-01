"""The check of a map finds what is wrong with it."""

import math
from dataclasses import replace

import pytest

from crucible.field import DECORATION, GATES, NOBODY, WALLS, Field, Kind, Thing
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
    dry = Thing(Kind.SHORE_FISH, 3.5, 3.5)
    assert _found(replace(FIELD, things=(*FIELD.things, dry)), "stands on land")


def test_a_cliff_of_two_steps_is_found() -> None:
    steep = bytearray(FIELD.size * FIELD.size)
    steep[500] = 2
    assert _found(replace(FIELD, heights=bytes(steep)), "more than one step")


def test_a_hole_in_a_wall_is_found() -> None:
    assert _found(_without(WALLED, *GATES), "has a hole")


def test_a_map_without_towns_is_refused() -> None:
    assert _found(Field(120, ()), "Town Center")


def _free_tiles(field: Field, tiles: list[tuple[int, int]]) -> tuple[Thing, ...]:
    taken = {tile for thing in field.things if thing.kind not in DECORATION for tile in thing.tiles()}
    return tuple(Thing(Kind.TREE, x + 0.5, y + 0.5) for x, y in tiles if (x, y) not in taken)


def test_one_start_without_its_wall_is_found() -> None:
    things = tuple(t for t in WALLED.things if not (t.player == 2 and t.kind in WALLS))
    assert _found(replace(WALLED, things=things), "wall")


def test_a_missing_piece_of_wall_with_forest_behind_it_is_found() -> None:
    town = WALLED.start(1)
    wall = [t for t in WALLED.things if t.player == 1 and t.kind is Kind.WALL]
    piece = max(wall, key=lambda t: t.x + t.y)
    things = tuple(t for t in WALLED.things if t != piece)
    around = [(int(piece.x) + dx, int(piece.y) + dy) for dx in range(-3, 4) for dy in range(-3, 4)]
    behind = [(x, y) for x, y in around if x + y > piece.x + piece.y - 1 and (x + 0.5, y + 0.5) != (piece.x, piece.y)]
    holed = replace(WALLED, things=things)
    assert math.dist((piece.x, piece.y), (town.x, town.y)) > 15
    assert _found(_with(holed, *_free_tiles(holed, behind)), "hole")


@pytest.mark.parametrize(("kind", "name"), [(Kind.VILLAGER, "Villagers"), (Kind.SCOUT, "Scout"), (Kind.SHEEP, "sheep")])
def test_missing_units_and_sheep_are_found(kind: Kind, name: str) -> None:
    assert _found(_without(FIELD, kind), name)


@pytest.mark.parametrize("kind", [Kind.GOLD, Kind.DEER])
def test_what_is_shut_in_by_trees_is_found(kind: Kind) -> None:
    town = FIELD.start(1)
    one = min((t for t in FIELD.things if t.kind is kind), key=lambda t: math.dist((t.x, t.y), (town.x, town.y)))
    pile = [t for t in FIELD.things if t.kind is kind and math.dist((t.x, t.y), (one.x, one.y)) < 6]
    tiles = {(int(t.x), int(t.y)) for t in pile}
    near = {(x + dx, y + dy) for x, y in tiles for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - tiles
    cleared = replace(FIELD, things=tuple(t for t in FIELD.things if (int(t.x), int(t.y)) not in near))
    assert _found(_with(cleared, *_free_tiles(cleared, sorted(near))), "cannot be reached")


def test_two_animals_on_one_tile_are_found() -> None:
    sheep = next(t for t in FIELD.things if t.kind is Kind.SHEEP)
    assert _found(_with(FIELD, Thing(Kind.DEER, sheep.x, sheep.y)), "same tile")


def test_wood_that_nobody_can_reach_yet_still_counts() -> None:
    town = FIELD.start(1)
    taken = {tile for thing in FIELD.things for tile in thing.tiles()}
    block = [
        (x, y)
        for x in range(FIELD.size)
        for y in range(FIELD.size)
        if 16 < math.dist((x + 0.5, y + 0.5), (town.x, town.y)) <= 29 and (x, y) not in taken and (x + y) % 2 == 0
    ]
    assert _found(_with(FIELD, *_free_tiles(FIELD, block)), "trees near the start and another")


def test_one_player_much_further_from_the_others_is_found() -> None:
    towns = tuple(Thing(Kind.TOWN_CENTER, x, y, n) for n, (x, y) in enumerate(((40, 40), (110, 40), (75, 101)), 1))
    bar = tuple(Thing(Kind.TREE, x + 0.5, 70.5) for x in range(12, 140))
    assert _found(Field(150, towns + bar), "nearest enemy")


def test_a_step_of_two_over_a_corner_is_found() -> None:
    steep = bytearray(FIELD.size * FIELD.size)
    for x, y, high in ((60, 60, 1), (61, 60, 1), (60, 61, 1), (61, 61, 2), (59, 59, 0)):
        steep[y * FIELD.size + x] = high
    for x, y in ((62, 60), (62, 61), (62, 62), (61, 62), (60, 62)):
        steep[y * FIELD.size + x] = 1
    steep[60 * FIELD.size + 60] = 0
    assert _found(replace(FIELD, heights=bytes(steep)), "more than one step")


def test_a_gate_that_leads_into_a_pocket_is_found() -> None:
    town = WALLED.start(1)
    gate = max((t for t in WALLED.things if t.player == 1 and t.kind in GATES), key=lambda t: t.x - town.x)
    x, top = int(gate.x), int(gate.y) - 2
    pocket = [(x + 4, y) for y in range(top - 2, top + 6)] + [(x + d, y) for d in (1, 2, 3) for y in (top - 2, top + 5)]
    cleared = replace(WALLED, things=tuple(t for t in WALLED.things if t.kind is not Kind.TREE))
    assert _found(_with(cleared, *_free_tiles(cleared, pocket)), "gate")
