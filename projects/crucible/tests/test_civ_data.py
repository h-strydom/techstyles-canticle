"""Every piece that we ship can be read, said and placed."""

import json
from typing import cast

import pytest

from crucible.civs.delivery import VERBS, Way, of_version
from crucible.civs.load import DATA, load, unknown_targets
from crucible.civs.model import Piece
from crucible.civs.offer import offered
from crucible.civs.words import SPECIAL, Words

CATALOGUE = load()
PIECES = list(CATALOGUE.pieces.values())


def test_every_target_is_in_a_table() -> None:
    assert unknown_targets(CATALOGUE) == []


@pytest.mark.parametrize("piece", PIECES, ids=[piece.key for piece in PIECES])
def test_every_version_has_a_card_and_a_way(piece: Piece) -> None:
    for version in piece.versions:
        card = Words(CATALOGUE).card(piece, version)
        assert card
        assert "_" not in card
        assert of_version(piece, version).way in Way


def test_no_word_for_a_verb_that_nobody_uses() -> None:
    used = {e.do for piece in PIECES for effects in piece.versions.values() for e in effects}
    assert set(SPECIAL) <= used
    assert set(VERBS) | {"gather_gold", "high_ground_resist"} >= used


def test_nothing_is_offered_without_a_written_result() -> None:
    root = DATA.parents[5]
    for piece, version in offered(CATALOGUE):
        proof = piece.proofs[version]
        assert proof.match in (root / proof.results).read_text(encoding="utf-8")


def test_the_first_pieces_can_be_done_with_a_scenario() -> None:
    first = cast("dict[str, str]", json.loads((DATA / "first_pieces.json").read_text(encoding="utf-8")))
    for key, reason in first.items():
        assert reason
        assert of_version(CATALOGUE.piece(key), "normal").way <= Way.TRIGGER


def test_each_civilization_has_pieces_or_is_named_as_without() -> None:
    with_pieces = {piece.civ for piece in PIECES}
    assert not with_pieces & set(CATALOGUE.without)
    assert len(with_pieces) + len(CATALOGUE.without) == 56
