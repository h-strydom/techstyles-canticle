"""A catalogue with made-up proofs, for the tests of mixing. No proof of it goes into the real data."""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

from crucible.bench.group import Chosen, choose
from crucible.civs.load import Catalogue, load
from crucible.civs.model import Piece, Proof
from crucible.civs.offer import digest
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import REMOVED, effects_of
from crucible.mixing import prices
from crucible.mixing.stock import Stock, stock

REAL = load()
PRICES = prices.load()
_RESULTS = "results.md"


def _proofs(catalogue: Catalogue, piece: Piece, matches: list[str]) -> Mapping[str, Proof]:
    found: dict[str, Proof] = {}
    for version in (*piece.versions, REMOVED):
        if not isinstance(choose(catalogue, piece.key, version), Chosen):
            continue
        try:
            effects = effects_of(piece, version)
            now = sent(catalogue, effects)
        except UndeliverableError:
            continue
        matches.append(f"made-up-{len(matches)}")
        found[version] = Proof(
            _RESULTS, matches[-1], digest(effects), delivered=now.delivered, targets=now.targets, game=catalogue.game
        )
    return found


def proven(repository: Path) -> Stock:
    """Give the stock as if a match had shown every version and removal that the script can give."""
    matches: list[str] = []
    pieces = {key: replace(piece, proofs=_proofs(REAL, piece, matches)) for key, piece in REAL.pieces.items()}
    _ = (repository / _RESULTS).write_text("\n".join(matches), encoding="utf-8")
    return stock(replace(REAL, pieces=pieces), repository)
