"""A higher version of a piece is at least as strong, takes nothing away, and reads differently."""

from collections.abc import Mapping
from pathlib import Path

import pytest

from crucible.civs.ladder import faults
from crucible.civs.load import Catalogue, effect, load
from crucible.civs.model import Group, Piece


def test_every_piece_that_we_ship() -> None:
    assert faults(load()) == []


def catalogue(normal: list[Mapping[str, object]], improved: list[Mapping[str, object]]) -> Catalogue:
    versions = {"normal": tuple(map(effect, normal)), "improved": tuple(map(effect, improved))}
    piece = Piece("Franks", "one", "bonus", versions)
    groups = {"riders": Group(("Riders",), things=("Knight", "Scout"))}
    return Catalogue({piece.key: piece}, groups, {"Knight": (38,), "Scout": (448,)}, {}, {})


def times(value: float, *on: str, stat: str = "hit_points", **more: object) -> dict[str, object]:
    return {"do": "times", "stat": stat, "on": list(on), "value": value, **more}


@pytest.mark.parametrize(
    ("normal", "improved", "fault"),
    [
        ([times(1.2, "Knight")], [times(1.1, "Knight")], "weaker"),
        ([times(1.2, "@riders")], [times(1.5, "Knight")], "weaker"),
        ([times(0.8, "Knight", stat="food_cost")], [times(0.9, "Knight", stat="food_cost")], "weaker"),
        ([times(1.2, "Knight")], [times(1.2, "Knight", from_age="castle")], "weaker"),
        ([times(1.2, "Knight")], [times(1.2, "Knight"), times(1.25, "Knight", stat="train_time")], "takes away"),
        ([times(1.2, "@riders")], [times(1.2, "Knight", "Scout")], "same effect"),
        ([times(1.2, "Knight")], [times(1.3, "Knight")], ""),
        # Times nought of a price is "free", which is more than any discount.
        ([times(0.8, "Knight", stat="gold_cost")], [times(0, "Knight", stat="gold_cost")], ""),
        ([times(0, "Knight", stat="gold_cost")], [times(0.5, "Knight", stat="gold_cost")], "weaker"),
        ([times(1.2, "Knight", from_age="castle")], [times(1.2, "Knight")], ""),
    ],
)
def test_one_step(normal: list[Mapping[str, object]], improved: list[Mapping[str, object]], fault: str) -> None:
    found = faults(catalogue(normal, improved))
    assert [each for each in found if fault in each] == found
    assert bool(found) == bool(fault)


def test_a_folder_is_read_as_before(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        _ = load(tmp_path)
