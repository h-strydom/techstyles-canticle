"""What is kept aside when a mod is replaced or removed: what somebody changed, and nothing else (#4423)."""

import json
import shutil
from pathlib import Path

import pytest
from made_mods import BUILT, HITTITES, build_writes, run

from ror_missions.swap import KEPT_ASIDE
from userfolder.marker import MARKER


def _with_info(profile: Path, monkeypatch: pytest.MonkeyPatch, by_the_game: str) -> Path:
    """Install a mod with an info.json, which the game then writes anew."""
    build_writes(monkeypatch, "first", BUILT)
    assert run(profile) == 0
    mod = profile / "mods" / "local" / HITTITES
    assert "info.json" in json.loads((mod / MARKER).read_text(encoding="utf-8"))["files"]
    _ = (mod / "info.json").write_text(by_the_game, encoding="utf-8")
    return mod


def test_what_the_game_writes_is_no_change_of_the_player(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = _with_info(profile, monkeypatch, "written by the game")
    _ = capsys.readouterr()
    assert run(profile, "--remove") == 0
    assert not mod.exists()
    assert not (profile / "mods" / KEPT_ASIDE).exists()
    said = capsys.readouterr().out.splitlines()
    assert said[-1] == f"Removed: {HITTITES}"


def test_a_removal_says_first_that_it_is_removed(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    build_writes(monkeypatch, "first")
    assert run(profile) == 0
    _ = (profile / "mods" / "local" / HITTITES / "first.txt").write_text("edited", encoding="utf-8")
    _ = capsys.readouterr()
    assert run(profile, "--remove") == 0
    removed, kept = capsys.readouterr().out.splitlines()[-2:]
    assert removed == f"Removed: {HITTITES}"
    assert "your copy is kept here" in kept


def test_old_copies_that_nobody_changed_are_cleared_away(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = _with_info(profile, monkeypatch, "written by the game")
    kept = profile / "mods" / KEPT_ASIDE
    for number in ("1", "2", "9"):
        _ = shutil.copytree(mod, kept / number / HITTITES)
    _ = (kept / "9" / HITTITES / BUILT[1]).write_text("my work", encoding="utf-8")
    assert run(profile) == 0
    assert [path.name for path in kept.iterdir()] == ["9"]
    assert "Cleared away 2 old copies" in capsys.readouterr().out


def test_says_that_it_looks_through_many_copies_before_it_clears_them(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = _with_info(profile, monkeypatch, "written by the game")
    for number in range(8):
        _ = shutil.copytree(mod, profile / "mods" / KEPT_ASIDE / str(number) / HITTITES)
    _ = capsys.readouterr()
    assert run(profile) == 0
    said = capsys.readouterr().out
    assert said.index("8 old copies") < said.index("Cleared away 8")
