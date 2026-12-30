"""The plants that stay out, so that units can be seen (4377)."""

import math
from dataclasses import replace
from itertools import product

from ror_missions.originals import Object, Original, Player
from ror_missions.undergrowth import left_bare

SHRUB, HOUSE, PALM, CLUMP = 407, 70, 152, 167  # Kinds of the original.
SIDE = 40


def _thing(number: int, kind: int, x: float, y: float) -> Object:
    return Object(number, kind, x, y, 0, 0, 2)


def _field(kind: int = SHRUB, per_tile: int = 2) -> list[Object]:
    places = [
        (x + part / per_tile + 0.2, y + 0.5) for x, y in product(range(SIDE), repeat=2) for part in range(per_tile)
    ]
    return [_thing(number, kind, x, y) for number, (x, y) in enumerate(places, start=1)]


def _mission(neutral: list[Object], owned: tuple[Object, ...] = ()) -> Original:
    person = Player(1, "Tribe", True, 1, "Stone Age", 0, 0, 0, 0, 50, (), (), (0,) * 8, owned, (), False)
    return Original(SIDE, SIDE, bytes(SIDE * SIDE), bytes(SIDE * SIDE), {}, (person,), tuple(neutral))


def _kept(mission: Original, spacing: float = 1.0) -> list[Object]:
    bare = left_bare(mission, spacing)
    return [thing for place, thing in enumerate(mission.neutral) if place not in bare]


def _apart(one: Object, other: Object) -> float:
    return math.dist((one.x, one.y), (other.x, other.y))


def test_plants_keep_apart_and_leave_no_hole() -> None:
    mission = _mission(_field())
    kept = _kept(mission)
    assert min(_apart(a, b) for a in kept for b in kept if a is not b) >= 1.0
    assert all(min(_apart(thing, each) for each in kept) < 1.0 for thing in mission.neutral)


def test_every_build_leaves_out_the_same_ones_whatever_the_order() -> None:
    mission = _mission(_field())
    turned = replace(mission, neutral=mission.neutral[::-1])
    assert {thing.id for thing in _kept(mission)} == {thing.id for thing in _kept(turned)}


def test_no_plant_stands_beside_what_a_player_owns() -> None:
    house = _thing(9000, HOUSE, 20.0, 20.0)
    kept = _kept(_mission(_field(), (house,)))
    assert kept
    assert min(_apart(thing, house) for thing in kept) >= 2.0


def test_more_stay_under_trees_than_in_the_open() -> None:
    trees = [_thing(10000 + x * SIDE + y, PALM, x + 0.5, y + 0.5) for x in range(SIDE // 2) for y in range(SIDE)]
    kept = _kept(_mission(_field() + trees), 2.0)
    shrubs = [thing for thing in kept if thing.kind == SHRUB]
    under = sum(thing.x < SIDE // 2 for thing in shrubs)
    assert under > 1.5 * (len(shrubs) - under)


def test_a_wider_spacing_keeps_fewer_and_none_keeps_all() -> None:
    mission = _mission(_field() + _field(CLUMP, 1))
    assert len(_kept(mission, 0)) == len(mission.neutral)
    assert len(_kept(mission, 1.5)) < len(_kept(mission, 0.7)) < len(mission.neutral)


def test_only_plants_stay_out() -> None:
    others = [_thing(20000 + x, kind, x + 0.5, 3.5) for x, kind in enumerate((HOUSE, PALM) * 10)]
    mission = _mission(_field() + others)
    assert set(others) <= set(_kept(mission, 3.0))
