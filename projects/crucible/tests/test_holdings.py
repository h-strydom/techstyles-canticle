"""Closed in three levels, and what a start can already hold: the same for all, and in nobody's way."""

import itertools
from collections import Counter

import pytest
from feature_maps import of

from crucible.field import Field, Kind

BUILT = (
    Kind.OUTPOST,
    Kind.TOWER,
    Kind.CASTLE,
    Kind.LUMBER_CAMP,
    Kind.MINING_CAMP,
    Kind.MILL,
    Kind.BARRACKS,
    Kind.ARCHERY_RANGE,
    Kind.STABLE,
    Kind.TOWN_CENTER,
)


def _held(field: Field, player: int) -> Counter[Kind]:
    return Counter(t.kind for t in field.things if t.player == player and t.kind in BUILT)


@pytest.mark.parametrize("start", ["open", "palisade", "fortified", "stone"])
@pytest.mark.parametrize("players", [2, 8])
def test_all_hold_the_same_and_everyone_can_walk_around_each_building(start: str, players: int) -> None:
    field = of("arabia-2", players, start=start, defence="castle", developed="town")
    held = [_held(field, p) for p in field.players()]
    assert all(each == held[0] for each in held)
    blocked = field.blocked()
    for thing in field.things:
        if thing.player and thing.kind in BUILT:
            own = set(thing.tiles())
            ring = {(x + dx, y + dy) for x, y in own for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - own
            assert not ring & blocked, thing


@pytest.mark.parametrize("dial", ["defence", "developed"])
def test_each_level_holds_what_the_one_below_gives(dial: str) -> None:
    levels = {"defence": ("none", "outposts", "towers", "castle"), "developed": ("none", "camps", "military", "town")}
    held = [_held(of("arabia-2", **{dial: level}), 1) for level in levels[dial]]
    for below, above in itertools.pairwise(held):
        assert below < above


def test_a_drop_off_site_stands_at_its_resource() -> None:
    field = of("arabia-2", developed="camps")
    beside = {Kind.LUMBER_CAMP: Kind.TREE, Kind.MILL: Kind.BERRIES}
    for site in (t for t in field.things if t.kind in (*beside, Kind.MINING_CAMP)):
        wanted = (beside[site.kind],) if site.kind in beside else (Kind.GOLD, Kind.STONE)
        assert min(max(abs(t.x - site.x), abs(t.y - site.y)) for t in field.things if t.kind in wanted) <= 4


@pytest.mark.parametrize("kind", ["divide", "pit", "black-forest-2"])
def test_every_map_with_levels_takes_them(kind: str) -> None:
    field = of(kind, 4, start="fortified", defence="castle", developed="town")
    assert _held(field, 1)[Kind.CASTLE] == 1
    assert any(t.kind is Kind.FORTIFIED_PALISADE for t in field.things)
