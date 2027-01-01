"""A map with the dial for sites gets them, and only where each can be fair."""

import random

import pytest

from crucible.field import Kind
from crucible.maps import make
from crucible.maps.fitted import fitted
from crucible.sites.data import SITES
from crucible.sites.pick import picked


def test_a_pick_holds_one_monument_at_most_and_no_ruin_twice() -> None:
    for seed in range(40):
        found = picked(random.Random(seed), "both", 8)
        assert sum(SITES[n].monument for n in found) == 1
        assert len(set(found)) == len(found) == 9
    assert {len(picked(random.Random(seed), "ruins", 2)) for seed in range(40)} == {1, 2}
    assert {picked(random.Random(seed), "monument", 3)[0] for seed in range(40)} == {0, 1, 2, 3}


@pytest.mark.parametrize(
    ("teams", "asked", "count"),
    [((0, 1), "monument", {1}), ((0, 1), "both", {2, 3}), ((0, 1, 2), "both", {4}), ((0, 1, 2, 3), "ruins", {4})],
)
def test_the_dial_puts_sites_on_the_map(teams: tuple[int, ...], asked: str, count: set[int]) -> None:
    field = make.make(make.Spec(3, "arabia-2", teams, {"sites": asked}))
    found = [t for t in field.things if t.kind is Kind.SITE]
    assert len(found) in count


@pytest.mark.parametrize(
    ("kind", "dials"),
    [("divide", {}), ("black-forest-2", {}), ("pit", {"centre": "mountain"}), ("pit", {"centre": "wood"})],
)
def test_a_map_without_a_fair_middle_offers_no_monument_to_three_sides(kind: str, dials: dict[str, str]) -> None:
    assert fitted(kind, {**dials, "sites": "both"}, (0, 1, 2))["sites"] == "ruins"
    assert fitted(kind, {**dials, "sites": "monument"}, (0, 1, 2))["sites"] == "none"
    assert fitted(kind, {**dials, "sites": "both"}, (0, 1))["sites"] == "both"
    with pytest.raises(ValueError, match="monument"):
        _ = make.make(make.Spec(1, kind, (0, 1, 2), {**dials, "sites": "monument"}))


def test_an_open_middle_offers_it_to_all() -> None:
    assert fitted("arabia-2", {"sites": "both"}, tuple(range(8)))["sites"] == "both"
    assert fitted("pit", {"sites": "both"}, tuple(range(8)))["sites"] == "both"


def test_what_a_crowded_map_has_no_room_for_is_not_offered() -> None:
    teams = (0, 0, 0, 0, 1, 1, 1, 1)
    assert fitted("pit", {"centre": "everything", "sites": "both"}, teams)["sites"] == "monument"
    for band in ("cliffs", "everything"):
        assert fitted("divide", {"band": band, "start": "stone"}, tuple(range(8)))["start"] == "open"
        assert fitted("divide", {"band": band, "start": "stone"}, teams)["start"] == "stone"
