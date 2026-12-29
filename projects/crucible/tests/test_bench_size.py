"""A full match has thousands of numbers and a hundred versions. Reading it must not grow with their product."""

from pathlib import Path

import pytest
from bench_matches import GAME, content, repository

from crucible.bench import record as records
from crucible.bench.group import CONTROL, Chosen, choose, matches
from crucible.bench.judge import judge
from crucible.bench.plan import Line, Plan, plan
from crucible.bench.result import read
from crucible.civs.load import load

NAMES = ("britons/shepherds", "celts/lumberjacks", "franks/foragers", "aztecs/villager_carry")


def _match() -> Plan:
    catalogue = load()
    chosen = [choose(catalogue, key, "normal") for key in NAMES]
    found = matches([each for each in chosen if isinstance(each, Chosen)])[0]
    return plan(catalogue, found, "canticle-bench-1", 123456)


def _shown(found: Plan) -> bytes:
    """Write the file of a match in which every effect works."""
    changes = {
        m.key: m
        for key in NAMES
        if isinstance(chosen := choose(load(), key, "normal"), Chosen)
        for m in chosen.measures
    }

    def reading(line: Line, stage: int) -> float:
        change = changes.get(line.key)
        if line.player == CONTROL or stage == 0 or change is None:
            return 10.0
        return 10.0 * change.value if change.op == "times" else 10.0 + change.value

    return content(found, reading)


def test_a_reading_is_looked_up_and_not_searched_for(monkeypatch: pytest.MonkeyPatch) -> None:
    catalogue, found = load(), _match()
    values = read(_shown(found), found.mark)
    compared: list[bool] = []
    equal = Line.__eq__

    def counting(self: Line, other: object) -> bool:
        compared.append(True)
        return equal(self, other)

    monkeypatch.setattr(Line, "__eq__", counting)
    _ = judge(catalogue, found, values)

    assert len(compared) < len(found.lines) * 20  # A search through the lines costs their number each time.


def test_a_record_is_judged_once_for_all_its_proofs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    found = _match()
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    _ = result.write_bytes(_shown(found))
    catalogue = load(folder)
    _ = records.record(catalogue, found, result, GAME, records.Places(root, folder))
    proven = load(folder)
    before = load()
    new = [key for key in NAMES if proven.piece(key).proofs != before.piece(key).proofs]
    assert len(new) > 1
    judged: list[str] = []

    def counting(*arguments: object) -> object:
        judged.append("once")
        return judge(*arguments)  # pyright: ignore[reportArgumentType] passed through

    monkeypatch.setattr(records, "judge", counting)
    _ = records.unbacked(proven, root)

    assert len(judged) <= 1  # The proofs that came with the data name records that are not here.
