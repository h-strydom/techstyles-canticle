"""The proofs of the packed program. It has no result files, so the packing reads them and writes one list.

The list holds each result file and match that a proof names and that was found there. `civs/offer.py` looks a
proof up in it where it would open the result file, and checks all else as it does in the repository.
"""

import json
from collections.abc import Iterator
from pathlib import Path

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Proof
from crucible.civs.offer import fault, proof_fault
from crucible.feats import book
from crucible.melee import glory
from crucible.melee.pool import Pool
from crucible.results import LIST

FILE_NAME = LIST


class LapsedProofError(Exception):
    """A proof does not hold, so the program is not packed."""


def _of_pool(pool: Pool) -> Iterator[tuple[str, Proof, tuple[Effect, ...] | None]]:
    """Give each proof of the pool with a name and the effects that it has to be of."""
    effects = {each.id: each.effects for each in pool.modifiers}
    for each in pool.modifiers:
        if each.proof:
            yield each.id, each.proof, each.effects
    for goal in pool.goals:
        if goal.proof:
            yield goal.id, goal.proof, None
    for enemy in pool.opponents:
        if enemy.proof:
            yield enemy.civ, enemy.proof, None
        for key, proof in enemy.seen.items():
            if proof:
                yield f"{enemy.civ} with {key}", proof, effects.get(key)


def _of_store(repository: Path) -> Iterator[str]:
    """Name each part of the Glory Store that is for sale by a finding that is not there."""
    findings = repository / "research" / "findings"
    for upgrade in glory.upgrades().values():
        for name, part in ((upgrade.name, upgrade), (f"{upgrade.name}'s mastery", upgrade.mastery)):
            if part and part.seen and not any(findings.glob(f"{part.seen}-*.md")):
                yield f"{name} names {part.seen}, which is no finding"


def _of_game(pool: Pool) -> Iterator[tuple[str, Proof, None]]:
    """Give the proofs of what the game itself has to do: the King's bonus and the numbers that feats count."""
    if pool.king_proof:
        yield "king_bonus", pool.king_proof, None
    for name, proof in book.proofs().items():
        yield name, proof, None


def checked(catalogue: Catalogue, pool: Pool, repository: Path) -> list[tuple[str, str]]:
    """Give the result file and match of every proof, when all of them hold.

    Raises:
        LapsedProofError: one does not hold. The message names each.
    """
    found: set[tuple[str, str]] = set()
    lapsed = list(_of_store(repository))
    for name, proof, effects in (*_of_pool(pool), *_of_game(pool)):
        lapsed += [f"{name} {said}"] if (said := fault(proof, effects, repository)) else []
        found.add((proof.results, proof.match))
    for piece in catalogue.pieces.values():
        for version, proof in piece.proofs.items():
            said = proof_fault(catalogue, piece, version, repository)
            lapsed += [f"{piece.key} {version} {said}"] if said else []
            found.add((proof.results, proof.match))
    if lapsed:
        raise LapsedProofError("These proofs do not hold:\n" + "\n".join(lapsed))
    return sorted(found)


def write(path: Path, proofs: list[tuple[str, str]]) -> None:
    """Write the list of the packed program."""
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(proofs, separators=(",", ":")) + "\n", encoding="utf-8")
