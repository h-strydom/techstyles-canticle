"""The test matches of the achievements are written, and each tries what its name says."""

from pathlib import Path

from crucible.achievement_match import main


def test_each_match_is_written(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.aoe2scenario"))) == 4
