"""The packed program has no result files. It offers what the packing found in them, and nothing else."""

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import POOL

from crucible import pack, packed_proofs
from crucible.civs.load import load
from crucible.civs.model import Proof
from crucible.civs.offer import digest, offered
from crucible.feats import book
from crucible.melee import glory, items
from crucible.melee import pool as pools
from crucible.melee.pool import Aim, Opponent, Pool
from crucible.screen import start

REAL = load()
PIECE, VERSION = next((piece, version) for piece in REAL.pieces.values() for version in piece.proofs)
# One made-up piece proof: the real one, pointed at a made-up result file.
PROOF = replace(PIECE.proofs[VERSION], results="results.md", match="match piece")
CATALOGUE = replace(REAL, pieces={PIECE.key: replace(PIECE, proofs={VERSION: PROOF})})


def _pool(results: str = "results.md") -> Pool:
    modifier = POOL.modifiers[0]
    proof = Proof(results, "match one", digest(modifier.effects))
    seen = Proof(results, "match one", "")
    enemy = Opponent("Franks", seen, {modifier.id: proof, "king": seen})
    return Pool((enemy,), (replace(modifier, proof=proof),), goals=(Aim("king", seen),))


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    _ = (tmp_path / "results.md").write_text("match one, match piece\n", encoding="utf-8")
    findings = tmp_path / "research" / "findings"
    findings.mkdir(parents=True)
    for upgrade in glory.upgrades().values():
        for part in (upgrade, upgrade.mastery):
            if part and part.seen:
                _ = (findings / f"{part.seen}-made-up.md").write_text("", encoding="utf-8")
    # The numbers of the game that are proven name their matches, and each packing checks them.
    for number in book.proofs().values():
        result = tmp_path / number.results
        result.parent.mkdir(parents=True, exist_ok=True)
        with result.open("a", encoding="utf-8") as file:
            _ = file.write(f"{number.match}\n")
    return tmp_path


def _packed(repository: Path, pool: Pool) -> Path:
    file = repository / packed_proofs.FILE_NAME
    packed_proofs.write(file, packed_proofs.checked(CATALOGUE, pool, repository))
    return file


def test_the_packed_list_offers_what_the_repository_offers(repository: Path) -> None:
    file = _packed(repository, _pool())
    assert pools.offered(_pool(), file) == pools.offered(_pool(), repository)
    assert pools.offered(_pool(), file).opponents[0].seen.keys() == {POOL.modifiers[0].id, "king"}
    assert offered(CATALOGUE, file) == offered(CATALOGUE, repository) != []


def test_what_was_not_checked_at_packing_is_not_offered(repository: Path) -> None:
    file = repository / packed_proofs.FILE_NAME
    packed_proofs.write(file, [])
    assert pools.offered(_pool(), file) == Pool()
    assert offered(CATALOGUE, file) == []


def test_other_effects_than_the_match_showed_are_refused_in_the_packed_program_too(repository: Path) -> None:
    file = _packed(repository, _pool())
    pool = _pool()
    changed = replace(pool.modifiers[0], effects=pool.modifiers[0].effects * 2)
    assert pools.offered(replace(pool, modifiers=(changed,)), file).modifiers == ()


@pytest.mark.parametrize("broken", ["pool", "piece"])
def test_packing_fails_when_a_proof_no_longer_holds(repository: Path, broken: str) -> None:
    text = "match piece" if broken == "pool" else "match one"
    _ = (repository / "results.md").write_text(text, encoding="utf-8")
    with pytest.raises(packed_proofs.LapsedProofError, match="Franks" if broken == "pool" else PIECE.key):
        _ = packed_proofs.checked(CATALOGUE, _pool(), repository)


def test_packing_stops_before_the_program_when_a_proof_lapsed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pools, "load", lambda: _pool("nowhere.md"))
    calls: list[Sequence[str]] = []
    assert pack.main(lambda command: calls.append(command) or 0, tmp_path) == 1
    assert not any("PyInstaller" in each for each in calls)


def test_the_packed_program_reads_its_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    here = tmp_path / "crucible" / "screen" / "start.py"
    monkeypatch.setattr(start, "__file__", str(here))
    assert start.results_folder() == here.parent
    here.parent.mkdir(parents=True)
    _ = (tmp_path / "crucible" / packed_proofs.FILE_NAME).write_text("[]", encoding="utf-8")
    assert start.results_folder() == tmp_path / "crucible" / packed_proofs.FILE_NAME


def test_an_upgrade_that_names_no_finding_stops_the_packing(repository: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    upgrade = replace(glory.upgrades()["granary"], seen="F-0001", mastery=None)
    monkeypatch.setattr(glory, "upgrades", lambda: {upgrade.id: upgrade})
    with pytest.raises(packed_proofs.LapsedProofError, match=upgrade.name):
        _ = packed_proofs.checked(CATALOGUE, _pool(), repository)
    _ = (repository / "research" / "findings" / "F-0001-seen.md").write_text("", encoding="utf-8")
    assert packed_proofs.checked(CATALOGUE, _pool(), repository)


@pytest.mark.parametrize("which", ["king_bonus", "kills"])
def test_the_bonus_of_the_king_and_the_numbers_of_the_feats_go_into_the_list(
    which: str, repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    proof = Proof("results.md", "match of the game", "")
    held = replace(_pool(), king_proof=proof if which == "king_bonus" else None)
    monkeypatch.setattr(book, "proofs", lambda: {"kills": proof} if which == "kills" else {})
    with pytest.raises(packed_proofs.LapsedProofError, match=which):
        _ = packed_proofs.checked(CATALOGUE, held, repository)
    _ = (repository / "results.md").write_text("match one, match piece, match of the game\n", encoding="utf-8")
    assert ("results.md", "match of the game") in packed_proofs.checked(CATALOGUE, held, repository)


def test_a_proof_of_an_item_that_does_not_hold_stops_the_packing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    listed = items.load()
    stave = items.by_name(listed)["stave"]
    lapsed = replace(stave, proofs={"normal": Proof("nowhere.md", "no match", "")})
    others = tuple(each for each in listed.items if each.id != stave.id)
    monkeypatch.setattr(items, "load", lambda: replace(listed, items=(*others, lapsed)))
    assert f"{lapsed.id} normal" in pack._list_proofs(tmp_path, start.results_folder())  # pyright: ignore[reportPrivateUsage] the step of the packing
