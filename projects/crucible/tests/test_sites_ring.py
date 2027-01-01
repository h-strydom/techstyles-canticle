"""Without teams: the monument in the middle and a ruin between each two neighbours."""

import math

import pytest

from crucible.field import BLOCKS, GATES, Field, Kind, Thing
from crucible.maps import make
from crucible.maps.walk import beside, distances
from crucible.sites import place, triggers
from crucible.sites.data import BY_ID, SITES
from crucible.sites.walks import SIDE, Ground

RUINS = [number for number, site in enumerate(SITES) if not site.monument]


def _walks(field: Field, site: Thing) -> list[float]:
    blocked = {tile for t in field.things if t.kind in BLOCKS and t.kind not in GATES for tile in t.tiles()}
    around = {way for tile in site.tiles() for way in beside(tile)} - blocked
    found: list[float] = []
    for player in field.players():
        start = [way for tile in field.start(player).tiles() for way in beside(tile)]
        reach = distances(field.size, blocked, start, 1000)
        found.append(min(reach[tile] for tile in around if tile in reach))
    return found


def _ringed(players: int, ruins: int) -> list[list[float]]:
    plain = make.make(make.Spec(3, "arabia-2", tuple(range(players))))
    field = place.on(plain, [BY_ID["monument-food"], *RUINS[:ruins]])
    sites = [t for t in field.things if t.kind is Kind.SITE]
    assert len(sites) == ruins + 1
    return [_walks(field, site) for site in sites]


@pytest.mark.parametrize("players", [3, 4, 5, 8])
def test_each_ruin_is_as_far_from_two_neighbours_and_all_are_as_far(players: int) -> None:
    monument, *ruins = _ringed(players, players)
    assert max(monument) - min(monument) <= 12
    nearest_two = [sorted(walks)[:2] for walks in ruins]
    assert all(b - a <= 12 for a, b in nearest_two), nearest_two
    assert max(b for _, b in nearest_two) - min(b for _, b in nearest_two) <= 14, nearest_two
    near = {n for walks in ruins for n in sorted(range(players), key=walks.__getitem__)[:2]}
    assert near == set(range(players))


@pytest.mark.parametrize("ruins", [1, 2])
def test_between_two_sides_each_ruin_is_as_far_from_both(ruins: int) -> None:
    _, *found = _ringed(2, ruins)
    assert all(abs(one - other) <= 12 for one, other in found), found


def test_the_fast_walk_is_the_walk() -> None:
    field = make.make(make.Spec(3, "divide", (0, 1)))
    blocked = field.blocked()
    ground = Ground(field.size, blocked)
    slow = distances(field.size, blocked, [(2, 2)], 10_000)
    fast = ground.walk([(2, 2)])
    assert all(math.isclose(fast[ground.index(tile)] / SIDE, way, abs_tol=1e-6) for tile, way in slow.items())


@pytest.mark.parametrize("ruins", [1, 2])
def test_a_ruin_of_a_duel_stands_out_on_a_flank_and_not_beside_the_monument(ruins: int) -> None:
    plain = make.make(make.Spec(3, "arabia-2", (0, 1)))
    field = place.on(plain, [BY_ID["monument-food"], *RUINS[:ruins]])
    middle = (field.size / 2, field.size / 2)
    _, *found = [math.dist((t.x, t.y), middle) for t in field.things if t.kind is Kind.SITE]
    assert min(found) > 0.2 * field.size, found


# Not every map has room for both. Such a map is not offered: `land.draw` then tries the next one.
@pytest.mark.parametrize("seed", [1, 3])
def test_no_soldier_stands_at_two_sites(seed: int) -> None:
    plain = make.make(make.Spec(seed, "black-forest-2", (0, 1)))
    field = place.on(plain, [BY_ID["monument-gold"], BY_ID["villagers"]])
    one, other = (t for t in field.things if t.kind is Kind.SITE)
    assert max(abs(one.x - other.x), abs(one.y - other.y)) >= 2 * triggers.REACH
