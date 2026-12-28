"""Nothing that was not seen working in the game is offered to a player."""

from crucible.civs.load import Catalogue
from crucible.civs.model import Piece


class UnprovenError(Exception):
    """Somebody tried to offer a version that no match has shown."""


def require_proof(piece: Piece, version: str) -> None:
    """Let a version pass to a player only with a proof.

    Raises:
        UnprovenError: no written result shows it.
    """
    if version not in piece.proofs:
        raise UnprovenError(f"{piece.key} {version} was not seen in the game, so it cannot be offered.")


def offered(catalogue: Catalogue) -> list[tuple[Piece, str]]:
    """Give every version that may be offered. Each pool of pieces is made from this."""
    return [
        (piece, version) for piece in catalogue.pieces.values() for version in piece.versions if version in piece.proofs
    ]
