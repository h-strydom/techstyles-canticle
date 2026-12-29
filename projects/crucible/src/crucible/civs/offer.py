"""Nothing that was not seen working in the game is offered to a player."""

import hashlib
import json
import re
from dataclasses import asdict
from pathlib import Path
from typing import cast

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Piece, Proof
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent


class UnprovenError(Exception):
    """Somebody tried to offer a version that no match has shown."""


def digest(effects: tuple[Effect, ...]) -> str:
    """Name a list of effects by what it does. A changed number gives another name.

    Fields at their default do not count, so that a new field does not take every proof away.
    """
    empty = ("", (), None, 0, False)
    fields = [cast("dict[str, object]", asdict(each)) for each in effects]
    said = [{key: value for key, value in each.items() if value not in empty} for each in fields]
    return hashlib.sha256(json.dumps(said, sort_keys=True).encode()).hexdigest()[:16]


def _names(text: str, match: str) -> bool:
    """Whether a text names a match as a whole: "match 1" is not in "match 10", and an empty name is nowhere."""
    return bool(match) and re.search(rf"(?<![\w-]){re.escape(match)}(?![\w-]|\.\w)", text) is not None


def fault(proof: Proof | None, effects: tuple[Effect, ...] | None, repository: Path) -> str:
    """Say what is wrong with a proof, or nothing. `effects` is None where a match only had to show a player."""
    if proof is None:
        return "was not seen in the game"
    if effects is not None and proof.effects != digest(effects):
        return "has other effects than the match showed"
    results = repository / proof.results
    if not results.is_file() or not _names(results.read_text(encoding="utf-8"), proof.match):
        return f"names a result that is not there: {proof.match} in {proof.results}"
    return ""


def proof_fault(catalogue: Catalogue, piece: Piece, version: str, repository: Path) -> str:
    """Say what is wrong with the proof of a version of a piece, or nothing."""
    proof, effects = piece.proofs.get(version), piece.versions[version]
    if found := fault(proof, effects, repository):
        return found
    assert proof  # `fault` refuses a missing one.
    if not catalogue.game or proof.game != catalogue.game:
        return f"was seen in another version of the game than {catalogue.game}"
    try:
        now = sent(catalogue, effects)
    except UndeliverableError as problem:
        return f"cannot be given: {problem}"
    if proof.targets != now.targets:
        return "reaches other units or technologies than the match showed"
    if proof.delivered != now.delivered:
        return "is given in another way than the match showed"
    return ""


def _fault(catalogue: Catalogue, piece: Piece, version: str, repository: Path) -> str:
    if piece.proposed:
        return "is a proposal that the owner has not taken"
    return proof_fault(catalogue, piece, version, repository)


def require_proof(catalogue: Catalogue, piece: Piece, version: str, repository: Path) -> None:
    """Let a version pass to a player only with a proof. `repository` is where the result files are.

    Raises:
        UnprovenError: no written result shows these effects.
    """
    if fault := _fault(catalogue, piece, version, repository):
        raise UnprovenError(f"{piece.key} {version} {fault}, so it cannot be offered.")


def offered(catalogue: Catalogue, repository: Path) -> list[tuple[Piece, str]]:
    """Give every version that may be offered. Each pool of pieces is made from this."""
    return [
        (piece, version)
        for piece in catalogue.pieces.values()
        for version in piece.versions
        if not _fault(catalogue, piece, version, repository)
    ]
