"""No building brings more than it costs."""

from collections.abc import Mapping

import pytest

from crucible.civs.load import Catalogue, effect, load
from crucible.civs.model import Group, Piece
from crucible.civs.worth import overpaid


def test_every_piece_that_we_ship() -> None:
    assert overpaid(load()) == []


def catalogue(*effects: Mapping[str, object]) -> Catalogue:
    piece = Piece("Wu", "one", "bonus", {"perfect": tuple(map(effect, effects))})
    groups = {"camps": Group(("camps",), things=("Mill", "Lumber Camp"))}
    return Catalogue({piece.key: piece}, groups, {}, {}, {})


def gift(value: int, on: str, resource: str = "food") -> dict[str, object]:
    return {"do": "build_bonus", "on": [on], "resources": [resource], "value": value}


@pytest.mark.parametrize(
    ("effects", "found"),
    [
        ([gift(110, "House")], ["wu/one perfect: House costs 25 and brings 110"]),
        ([gift(70, "Mill"), gift(40, "Mill", "stone")], ["wu/one perfect: Mill costs 100 and brings 110"]),
        ([gift(200, "@camps")], [f"wu/one perfect: {b} costs 100 and brings 200" for b in ("Mill", "Lumber Camp")]),
        ([gift(100, "@camps")], []),
    ],
)
def test_one_piece(effects: list[Mapping[str, object]], found: list[str]) -> None:
    assert overpaid(catalogue(*effects)) == found
