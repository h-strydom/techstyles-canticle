"""The sum of what a build reads, from made-up files."""

from pathlib import Path

import pytest

from ror_missions import inputs

CAMPAIGN = "Reign of the Hittites"


@pytest.fixture
def sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A made-up game, repository and lock file."""
    for name in ("game/one.dds", "kept/mission.json", "uv.lock"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        _ = (tmp_path / name).write_text("first", encoding="utf-8")

    def read(_campaign: str, game: Path) -> list[Path]:
        return [game / "one.dds"]

    monkeypatch.setattr(inputs, "game_files", read)
    monkeypatch.setattr(inputs, "KEPT", tmp_path / "kept")
    monkeypatch.setattr(inputs, "LOCK", tmp_path / "uv.lock")
    return tmp_path


@pytest.mark.parametrize("changed", ["game/one.dds", "kept/mission.json", "kept/new.json", "uv.lock"])
def test_the_sum_differs_when_something_that_is_read_differs(changed: str, sources: Path) -> None:
    before = inputs.inputs_of([CAMPAIGN], sources / "game")
    assert inputs.inputs_of([CAMPAIGN], sources / "game") == before
    _ = (sources / changed).write_text("second", encoding="utf-8")
    assert inputs.inputs_of([CAMPAIGN], sources / "game") != before


def test_a_game_that_was_moved_is_the_same(sources: Path) -> None:
    before = inputs.inputs_of([CAMPAIGN], sources / "game")
    moved = (sources / "game").rename(sources / "other drive")
    assert inputs.inputs_of([CAMPAIGN], moved) == before
