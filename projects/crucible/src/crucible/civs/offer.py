"""Nothing that was not seen working in the game is offered to a player."""

import hashlib
import json
import re
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import cast

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect, Piece, Proof
from crucible.give.allied import given_to_allies
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import REMOVED, effects_of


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


@lru_cache
def _listed(packed: Path) -> frozenset[tuple[str, str]]:
    """Read what the packing found in the result files, each as the file and the match."""
    listed = cast("list[list[str]]", json.loads(packed.read_text(encoding="utf-8")))
    return frozenset((results, match) for results, match in listed)


def _written(proof: Proof, repository: Path) -> bool:
    """Say whether the result file names the match. The packed program has the list of its packing instead."""
    if repository.is_file():
        return (proof.results, proof.match) in _listed(repository)
    results = repository / proof.results
    return results.is_file() and _names(results.read_text(encoding="utf-8"), proof.match)


def fault(proof: Proof | None, effects: tuple[Effect, ...] | None, repository: Path) -> str:
    """Say what is wrong with a proof, or nothing. `effects` is None where a match only had to show a player.

    `repository` is the top folder of the repository, or the list of the packed program.
    """
    if proof is None:
        return "was not seen in the game"
    if effects is not None and proof.effects != digest(effects):
        return "has other effects than the match showed"
    if not _written(proof, repository):
        return f"names a result that is not there: {proof.match} in {proof.results}"
    return ""


def _other_game(catalogue: Catalogue, proof: Proof | None) -> str:
    if proof and catalogue.game and proof.game == catalogue.game:
        return ""
    return f"was seen in another version of the game than {catalogue.game}"


def _unshared(catalogue: Catalogue, piece: Piece, version: str, effects: tuple[Effect, ...]) -> str:
    if not any(each.team for each in effects):
        return ""
    seen = catalogue.allies.get(f"{piece.key}:{version}")
    try:
        given = given_to_allies(catalogue, effects)
    except UndeliverableError as problem:
        return f"cannot be given: {problem}"
    if seen and seen.given == given and seen.game == catalogue.game:
        return ""
    return "has a part for the allies that nobody has seen on an ally as it is now given"


def proof_fault(catalogue: Catalogue, piece: Piece, version: str, repository: Path) -> str:
    """Say what is wrong with the proof of a version of a piece, or nothing."""
    try:
        effects = effects_of(piece, version)
    except UndeliverableError as problem:
        return f"cannot be taken away: {problem}"
    proof = piece.proofs.get(version)
    if found := fault(proof, effects, repository) or _other_game(catalogue, proof):
        return found
    assert proof  # `fault` refuses a missing one.
    try:
        now = sent(catalogue, effects)
    except UndeliverableError as problem:
        return f"cannot be given: {problem}"
    if proof.targets != now.targets:
        return "reaches other units or technologies than the match showed"
    if proof.delivered != now.delivered:
        return "is given in another way than the match showed"
    return _unshared(catalogue, piece, version, effects)


def _fault(catalogue: Catalogue, piece: Piece, version: str, repository: Path) -> str:
    if piece.proposed:
        return "is a proposal that the owner has not taken"
    return proof_fault(catalogue, piece, version, repository)


def removal_fault(catalogue: Catalogue, piece: Piece, repository: Path) -> str:
    """Say why a civilization cannot have this piece of its own taken away, or nothing."""
    return _fault(catalogue, piece, REMOVED, repository)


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
