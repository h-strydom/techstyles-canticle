"""What the game was seen to do: the versions that can be given and the own pieces that can be taken away."""

from dataclasses import dataclass, field
from pathlib import Path

from crucible.civs.ladder import Key, strengths
from crucible.civs.load import Catalogue
from crucible.civs.model import SLOTS, Effect, Piece
from crucible.civs.offer import offered, removal_fault


@dataclass(frozen=True)
class Stock:
    """Mixing takes from this and from nothing else."""

    catalogue: Catalogue
    offered: frozenset[tuple[str, str]]  # key and version
    removable: frozenset[str]
    _known: dict[tuple[Effect, ...], dict[Key, float]] = field(default_factory=dict, compare=False)

    def strengths(self, effects: tuple[Effect, ...]) -> dict[Key, float]:
        """Give what a list of effects is worth. Dealing an offer asks this thousands of times."""
        if effects not in self._known:
            self._known[effects] = strengths(self.catalogue, effects)
        return self._known[effects]

    def own(self, civ: str) -> tuple[Piece, ...]:
        """Give the pieces of a civilization, one for each of its slots."""
        found = [each for each in self.catalogue.pieces.values() if each.civ == civ]
        return tuple(sorted(found, key=lambda piece: SLOTS.index(piece.slot)))


def stock(catalogue: Catalogue, repository: Path) -> Stock:
    """Take what the written results show. `repository` is where the result files are."""
    return Stock(
        catalogue,
        frozenset((piece.key, version) for piece, version in offered(catalogue, repository)),
        frozenset(key for key, piece in catalogue.pieces.items() if not removal_fault(catalogue, piece, repository)),
    )
