"""Only what a written result shows reaches a player."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import POOL

from crucible.civs.load import BadDataError
from crucible.civs.model import Proof
from crucible.civs.offer import digest
from crucible.melee import pool
from crucible.melee.pool import Opponent, Pool


def test_the_shipped_pool_offers_nothing_without_proof() -> None:
    found = pool.offered(pool.load(), Path(__file__).parents[3])
    assert all(each.proof or each.asked for each in found.modifiers)
    assert all(each.proof for each in found.opponents)


def test_test_data_is_never_offered(tmp_path: Path) -> None:
    assert pool.offered(POOL, tmp_path) == Pool()


def test_only_a_proof_of_the_same_effects_is_kept(tmp_path: Path) -> None:
    _ = (tmp_path / "results.md").write_text("match one\n", encoding="utf-8")
    seen = Proof("results.md", "match one", "")
    first, second = POOL.modifiers[:2]
    good = replace(first, proof=Proof("results.md", "match one", digest(first.effects), level=first.levels))
    stale = replace(second, proof=Proof("results.md", "match one", digest(first.effects)))
    opponents = (
        Opponent("Franks", seen, {good.id: good.proof, stale.id: stale.proof}),
        Opponent("Goths", None, {good.id: good.proof}),
        Opponent("Huns", replace(seen, match="match two")),
    )
    found = pool.offered(Pool(opponents, (good, stale)), tmp_path)
    assert found.modifiers == (good,)
    assert [(each.civ, list(each.seen)) for each in found.opponents] == [("Franks", [good.id])]


@pytest.mark.parametrize(("kind", "points", "levels"), [("boon", -5, 1), ("curse", 0, 1), ("global", 5, 2)])
def test_a_modifier_without_meaning_is_refused(tmp_path: Path, kind: str, points: int, levels: int) -> None:
    file = tmp_path / "pool.json"
    modifier = {"id": "x", "name": "X", "kind": kind, "points": points, "levels": levels}
    _ = file.write_text(json.dumps({"test": True, "enemies": [], "modifiers": [modifier]}), encoding="utf-8")
    with pytest.raises(BadDataError):
        _ = pool.load(file)
