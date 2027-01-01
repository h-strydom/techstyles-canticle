"""Every piece that we ship can be read, said and placed."""

import pytest

from crucible.civs.costs import changes_nothing
from crucible.civs.delivery import VERBS, Way, of_version
from crucible.civs.load import DATA, load, unknown_targets
from crucible.civs.model import Piece
from crucible.civs.offer import proof_fault
from crucible.civs.special import SPECIAL
from crucible.civs.words import Words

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
    assert set(VERBS) <= used
    assert set(VERBS) | {"gather_gold", "high_ground_resist"} >= used


def test_every_proof_holds() -> None:
    faults = [
        f"{piece.key} {version} {found}"
        for piece in PIECES
        for version in piece.proofs
        if (found := proof_fault(CATALOGUE, piece, version, DATA.parents[5]))
    ]
    assert faults == []


def test_no_effect_makes_cheaper_what_costs_nothing() -> None:
    assert CATALOGUE.costs
    found = [
        f"{piece.key} {version}: {each.stat or each.do} of {', '.join(each.on or each.technologies)}"
        for piece in PIECES
        for version, effects in piece.versions.items()
        for each in effects
        if changes_nothing(CATALOGUE, each)
    ]
    assert found == []


def test_each_civilization_has_pieces() -> None:
    assert len({piece.civ for piece in PIECES}) == 56
