"""A record is committed to a public repository, where a scanner looks at it for secrets."""

import re
from pathlib import Path

from bench_matches import GAME, content, given, planned, repository

from crucible.bench.plan import load_plan, stored
from crucible.bench.record import Places, record, unbacked
from crucible.civs.load import load


def test_a_record_names_no_piece_as_a_key(tmp_path: Path) -> None:
    """The scanner takes `"key": "<some text>"` for a secret, and then no proof can be committed."""
    found = planned(load(), "britons/shepherds:normal")
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    _ = result.write_bytes(content(found, given(lambda rate: rate * 1.25)))

    _ = record(load(folder), found, result, GAME, Places(root, folder))

    (written,) = (root / "projects" / "crucible" / "proofs").glob("*.json")
    assert not re.search(r'"key":\s*"', written.read_text(encoding="utf-8"))
    assert unbacked(load(folder), root) == []


def test_a_plan_written_with_keys_still_loads(tmp_path: Path) -> None:
    """Matches that are made but not yet played name their pieces so."""
    found = planned(load(), "britons/shepherds:normal")
    path = tmp_path / "old.plan.json"
    _ = path.write_text(stored(found).replace('"piece":', '"key":'), encoding="utf-8")

    assert load_plan(path) == found
