import math
from dataclasses import replace

import pytest

from crucible import field_maker
from crucible.battle import Battle
from crucible.field import ENEMY, NOBODY, YOU, Field, Kind, Thing
from crucible.field_check import problems

FIELD = field_maker.make(1)


@pytest.mark.parametrize("seed", range(30))
def test_every_seed_gives_a_map_that_passes_the_checks(seed: int) -> None:
    assert problems(field_maker.make(seed)) == []


def test_a_map_follows_from_its_seed() -> None:
    assert field_maker.make(1) == FIELD
    assert field_maker.make(2) != FIELD


def test_both_players_get_the_same_turned_by_half_a_circle() -> None:
    turned = {(t.kind, FIELD.size - t.x, FIELD.size - t.y) for t in FIELD.things if t.player != ENEMY}
    other = {(t.kind, t.x, t.y) for t in FIELD.things if t.player != YOU}
    assert turned == other


def test_nothing_stands_on_anything_that_fills_its_place() -> None:
    tiles = [tile for thing in FIELD.things for tile in thing.tiles()]
    assert len(tiles) == len(set(tiles))


def _without(field: Field, kind: Kind) -> Field:
    return replace(field, things=tuple(t for t in field.things if t.kind is not kind))


@pytest.mark.parametrize(
    ("kind", "name"), [(Kind.GOLD, "gold mines"), (Kind.STONE, "stone mines"), (Kind.TREE, "trees")]
)
def test_a_missing_resource_is_found(kind: Kind, name: str) -> None:
    assert any(name in problem for problem in problems(_without(FIELD, kind)))


def test_a_wall_of_trees_across_the_map_leaves_no_way() -> None:
    one, other = FIELD.start(YOU), FIELD.start(ENEMY)
    along_x = abs(one.x - other.x) > abs(one.y - other.y)
    wall = tuple(
        Thing(Kind.TREE, *((60.5, n + 0.5) if along_x else (n + 0.5, 60.5)), NOBODY) for n in range(FIELD.size)
    )
    assert "There is no way on foot between the players." in problems(replace(FIELD, things=FIELD.things + wall))


def test_a_start_that_is_shut_in_has_no_room() -> None:
    town = FIELD.start(YOU)
    ring = tuple(
        Thing(Kind.STONE, town.x + dx + 0.5, town.y + dy + 0.5)
        for dx in range(-5, 5)
        for dy in range(-5, 5)
        if max(abs(dx + 0.5), abs(dy + 0.5)) > 3
    )
    found = problems(replace(FIELD, things=FIELD.things + ring))
    assert any("free tiles around the start" in problem for problem in found)


def test_players_close_to_each_other_are_found() -> None:
    things = (Thing(Kind.TOWN_CENTER, 20, 20, YOU), Thing(Kind.TOWN_CENTER, 30, 20, ENEMY))
    assert "The players are less than 60 tiles apart." in problems(Field(120, things))


def test_a_map_without_both_towns_or_with_objects_outside_is_refused() -> None:
    assert problems(Field(120, ())) == ["Each of the two players needs exactly one Town Center."]
    outside = replace(FIELD, things=(*FIELD.things, Thing(Kind.TREE, 130.5, 3.5)))
    assert problems(outside) == ["1 tiles of objects lie outside the map."]


def test_a_seed_without_a_good_map_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    def refused(_field: Field) -> list[str]:
        return ["never good"]

    monkeypatch.setattr(field_maker, "problems", refused)
    with pytest.raises(field_maker.NoMapError, match="never good"):
        _ = field_maker.make(1)
    monkeypatch.setattr(field_maker, "SIZE", 20)
    with pytest.raises(field_maker.NoMapError, match="no room"):
        _ = field_maker.make(1)


def test_a_short_battle_puts_the_enemy_close_to_you() -> None:
    field = Battle(seed=1, mark=1, short=True).field()
    enemy = [t for t in field.things if t.player == ENEMY]
    assert [t.kind for t in enemy] == [Kind.BARRACKS, Kind.VILLAGER]
    assert all(8 <= math.dist((t.x, t.y), (field.start(YOU).x, field.start(YOU).y)) <= 16 for t in enemy)
    assert sum(t.kind is Kind.MILITIA for t in field.things) == 10
    tiles = [tile for thing in field.things for tile in thing.tiles()]
    assert len(tiles) == len(set(tiles))
