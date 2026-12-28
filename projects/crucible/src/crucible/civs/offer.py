"""Nothing that was not seen working in the game is offered to a player."""

import hashlib
import json
import re
from dataclasses import asdict
from pathlib import Path
from typing import cast

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Piece, Proof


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


def _fault(piece: Piece, version: str, repository: Path) -> str:
    if piece.proposed:
        return "is a proposal that the owner has not taken"
    return fault(piece.proofs.get(version), piece.versions[version], repository)


def require_proof(piece: Piece, version: str, repository: Path) -> None:
    """Let a version pass to a player only with a proof. `repository` is where the result files are.

    Raises:
        UnprovenError: no written result shows these effects.
    """
    if fault := _fault(piece, version, repository):
        raise UnprovenError(f"{piece.key} {version} {fault}, so it cannot be offered.")


def offered(catalogue: Catalogue, repository: Path) -> list[tuple[Piece, str]]:
    """Give every version that may be offered. Each pool of pieces is made from this."""
    return [
        (piece, version)
        for piece in catalogue.pieces.values()
        for version in piece.versions
        if not _fault(piece, version, repository)
    ]
