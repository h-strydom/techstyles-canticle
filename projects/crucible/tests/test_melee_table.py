"""The command that shows what the rules do."""

from pathlib import Path

import pytest

from crucible.melee import table
from crucible.melee.__main__ import main


def test_the_command_prints_the_table_and_marks_test_data(capsys: pytest.CaptureFixture[str]) -> None:
    file = Path(__file__).parent / "data" / "melee_pool.json"
    assert main([str(file), "--count", "50"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("TEST DATA")
    assert out[1] == table.HEADER
    assert sum(int(line.split()[3]) for line in out[2:]) == 50
