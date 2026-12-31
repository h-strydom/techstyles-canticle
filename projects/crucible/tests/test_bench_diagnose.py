"""The diagnosis match is written whole, and its result can be shown."""

import json
import struct
from pathlib import Path

import pytest

from crucible.bench import diagnose
from crucible.bench.__main__ import main
from scenarios.library import opened


def test_the_diagnosis_match_is_written_and_its_result_shown(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["diagnose", "--out", str(tmp_path)]) == 0
    plan = tmp_path / "canticle-bench-diagnose.plan.json"
    scenario = opened(tmp_path / "canticle-bench-diagnose.aoe2scenario")
    said = "".join(e.message for t in scenario.trigger_manager.triggers for e in t.effects)

    assert all(f"LOOK {letter}" in said for letter in "ABCD")
    result = tmp_path / "match.xsdat"
    mark = json.loads(plan.read_text(encoding="utf-8"))["mark"]
    _ = result.write_bytes(struct.pack("<3i", 7342, 1, mark) + struct.pack("<iifiif", 0, 1, 77.0, -1, 1, 0.0))
    _ = capsys.readouterr()

    assert main(["read", str(plan), str(result), "--game", "101.103.57257"]) == 0
    shown = capsys.readouterr().out
    assert all(row.name in shown for row in diagnose.ROWS)
    assert "77" in shown
