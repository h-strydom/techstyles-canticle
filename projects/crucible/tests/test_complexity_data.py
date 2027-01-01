"""Every piece has a cost, every civilization a room, and both follow their written rules."""

import pytest

from crucible.civs.load import load as load_pieces
from crucible.complexity.load import load, load_corrections, load_shards
from crucible.complexity.work_out import KINDS, costs, room_of

PIECES = load_pieces().pieces
PRICES = load()
CIVS = sorted({piece.civ for piece in PIECES.values()})


def test_every_piece_has_a_cost_in_the_range_of_its_kind() -> None:
    assert set(PRICES.costs) == set(PIECES)
    for key, cost in PRICES.costs.items():
        low, high = KINDS[PIECES[key].slot]
        assert low <= cost <= high, key


def test_the_written_costs_are_what_the_rule_and_the_corrections_give() -> None:
    assert dict(PRICES.costs) == costs(PIECES, load_shards(), load_corrections())


def test_a_correction_names_a_piece_and_says_why() -> None:
    found = load_corrections()

    assert set(found) <= set(PIECES)
    assert all(each.reason.strip() for each in found.values())


def test_a_dearer_bonus_in_shards_never_costs_less() -> None:
    shards = load_shards()
    plain = costs(PIECES, shards, {})
    bonuses = sorted((shards[key], plain[key]) for key in shards if PIECES[key].slot == "bonus")

    assert [cost for _, cost in bonuses] == sorted(cost for _, cost in bonuses)


def test_every_civilization_has_a_room_and_a_thinner_tree_never_a_smaller_one() -> None:
    assert sorted(PRICES.rooms) == CIVS
    found = sorted((PRICES.lacks[civ], PRICES.rooms[civ]) for civ in CIVS)
    assert [room for _, room in found] == sorted(room for _, room in found)
    assert (min(PRICES.rooms.values()), max(PRICES.rooms.values())) == (40, 70)


@pytest.mark.parametrize(("lacks", "room"), [(10, 40), (30, 55), (50, 70)])
def test_the_room_grows_evenly_from_the_fullest_tree_to_the_thinnest(lacks: int, room: int) -> None:
    assert room_of(lacks, fewest=10, most=50) == room


def test_every_unique_unit_fits_into_every_civilization() -> None:
    dearest = max(PRICES.costs[key] for key, piece in PIECES.items() if piece.slot == "unit")

    assert dearest <= min(PRICES.rooms.values())
