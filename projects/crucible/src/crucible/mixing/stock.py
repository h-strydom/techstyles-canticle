"""What the game was seen to do: the versions that can be given and the own pieces that can be taken away."""

from dataclasses import dataclass, field
from pathlib import Path

from crucible.bench.castle import unit_of
from crucible.bench.group import Chosen, choose
from crucible.civs.ladder import Key, strengths
from crucible.civs.load import Catalogue
from crucible.civs.model import SLOTS, Effect, Piece
from crucible.civs.offer import offered, removal_fault
from crucible.complexity.load import Prices
from crucible.complexity.load import load as load_prices
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import REMOVED, effects_of


@dataclass(frozen=True)
class Stock:
    """Your Civs takes from this and from nothing else."""

    catalogue: Catalogue
    offered: frozenset[tuple[str, str]]  # key and version
    removable: frozenset[str]
    prices: Prices = field(default_factory=load_prices, compare=False)
    _known: dict[tuple[Effect, ...], dict[Key, float]] = field(default_factory=dict, compare=False)

    def strengths(self, effects: tuple[Effect, ...]) -> dict[Key, float]:
        """Give what a list of effects is worth. Dealing a run's cards asks this thousands of times."""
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


def _triable(catalogue: Catalogue, piece: Piece, version: str) -> bool:
    """Say whether some match of the bench can try this: one that reads numbers, or for a unit a castle match."""
    if isinstance(choose(catalogue, piece.key, version), Chosen):
        return True
    try:
        _ = unit_of(catalogue, piece.key)
    except UndeliverableError:
        return False
    return True


def _givable(catalogue: Catalogue, piece: Piece, version: str) -> bool:
    if not _triable(catalogue, piece, version):
        return False
    try:
        _ = sent(catalogue, effects_of(piece, version))
    except UndeliverableError:
        return False
    return True


def unproven(catalogue: Catalogue) -> Stock:
    """Give all that the script can give, seen or not. Only for made-up data, of which nothing goes to the game."""
    taken = {key for key, piece in catalogue.pieces.items() if not piece.proposed}
    return Stock(
        catalogue,
        frozenset(
            (key, version)
            for key in taken
            for version in catalogue.pieces[key].versions
            if _givable(catalogue, catalogue.pieces[key], version)
        ),
        frozenset(key for key in taken if _givable(catalogue, catalogue.pieces[key], REMOVED)),
    )
