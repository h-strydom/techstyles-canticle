"""A unique technology's part for the allies needs its own record of a yes, apart from the proofs."""

from dataclasses import replace
from pathlib import Path

import pytest

from crucible.bench import ally
from crucible.civs.load import Catalogue, ally_records, load
from crucible.civs.model import Proof
from crucible.civs.offer import digest, proof_fault
from crucible.give.sent import sent
from crucible.give.take import effects_of

CATALOGUE = load()
_KEY = "berbers/kasbah"


def _proven(catalogue: Catalogue, folder: Path) -> str:
    """Say what is wrong with the piece when its own part has a fresh proof, as a bench reading writes it."""
    effects = effects_of(catalogue.piece(_KEY), "normal")
    now = sent(catalogue, effects)
    _ = (folder / "results.md").write_text("match one", encoding="utf-8")
    proof = Proof("results.md", "match one", digest(effects), 1, now.delivered, now.targets, catalogue.game)
    return proof_fault(catalogue, replace(catalogue.piece(_KEY), proofs={"normal": proof}), "normal", folder)


def _seen(folder: Path) -> Catalogue:
    ally.write(CATALOGUE, folder, f"{_KEY}:normal", "look match", "the ally's Castle worked faster")
    return replace(CATALOGUE, allies=ally_records(folder))


def test_the_part_for_the_allies_is_offered_only_with_its_record(tmp_path: Path) -> None:
    assert _proven(CATALOGUE, tmp_path)
    assert not _proven(_seen(tmp_path), tmp_path)


def test_the_record_lapses_when_the_ally_gets_something_else(tmp_path: Path) -> None:
    seen = _seen(tmp_path)
    piece = seen.piece(_KEY)
    changed = tuple(replace(each, value=2.0) for each in piece.versions["normal"])
    other = replace(piece, versions={**piece.versions, "normal": changed})

    assert _proven(replace(seen, pieces={**seen.pieces, _KEY: other}), tmp_path)


def test_a_piece_with_nothing_for_the_allies_gets_no_record(tmp_path: Path) -> None:
    with pytest.raises(ally.NoTeamPartError):
        ally.write(CATALOGUE, tmp_path, "britons/shepherds:normal", "look match", "seen")
