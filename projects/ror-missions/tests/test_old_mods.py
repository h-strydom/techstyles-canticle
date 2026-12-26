"""What is in the game already: nothing that somebody made or changed is lost, also when a run is stopped."""

import os
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

import pytest
from made_mods import BUILT, HITTITES, build_writes, files_of, run, write

from ror_missions import install
from ror_missions.campaigns import Mission

OURS = f"local/{HITTITES}"


@pytest.fixture
def mods(profile: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The mods of a player who has ours installed, and a newer build."""
    build_writes(monkeypatch, "old", BUILT)
    assert run(profile) == 0
    build_writes(monkeypatch, "new", BUILT)
    return profile / "mods"


def _contents(folder: Path) -> str:
    return (folder / "info.json").read_text(encoding="utf-8")


def _kept(mods: Path) -> list[Path]:
    """Find every old mod outside the folder that the game reads."""
    return [path.parent for path in mods.rglob("info.json") if "local" not in path.relative_to(mods).parts]


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_leaves_a_copy_of_ours_under_another_name(more: list[str], mods: Path) -> None:
    copy = mods / "local" / "My own version"
    _ = shutil.copytree(mods / OURS, copy)
    write(copy, ["info.json"], "mine")
    assert run(mods.parent, *more) == 0
    assert _contents(copy) == "mine"


def test_replaces_ours_under_a_name_that_we_gave_it_before(mods: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    build_writes(monkeypatch, "older", BUILT)
    shutil.rmtree(mods / OURS)

    def renamed(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        write(work / "mod" / "An older name", BUILT, "older")
        assert missions
        return work / "mod" / "An older name"

    monkeypatch.setattr(install, "build", renamed)
    assert run(mods.parent) == 0
    monkeypatch.setattr("ror_missions.installed.FORMER_NAMES", {"reign-of-the-hittites": ("An older name",)})
    build_writes(monkeypatch, "new", BUILT)
    assert run(mods.parent) == 0
    assert sorted(path.name for path in (mods / "local").iterdir()) == [HITTITES, "Somebody else's"]


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_refuses_to_delete_a_file_that_somebody_added(
    more: list[str], mods: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(mods / OURS, ["modes/my notes.txt"], "mine")
    before = files_of(mods)
    assert run(mods.parent, *more) == 2
    assert files_of(mods) == before
    assert "my notes.txt" in capsys.readouterr().err


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_does_not_count_the_files_that_windows_adds(more: list[str], mods: Path) -> None:
    write(mods / OURS, ["Thumbs.db", "modes/desktop.ini"], "windows")
    assert run(mods.parent, *more) == 0
    assert _kept(mods) == []


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_keeps_a_mod_with_a_changed_file_outside_the_game(
    more: list[str], mods: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(mods / OURS, ["modes/campaign/one.json"], "mine")
    _ = capsys.readouterr()
    assert run(mods.parent, *more) == 0
    (kept,) = _kept(mods)
    assert (kept / "modes/campaign/one.json").read_text(encoding="utf-8") == "mine"
    assert str(kept) in capsys.readouterr().out
    assert run(mods.parent, *more) == 0
    assert _kept(mods) == [kept]


def test_keeps_the_old_mod_when_it_cannot_be_put_back(
    mods: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if target.parent.name == "local":
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    monkeypatch.setattr("ror_missions.swap.PAUSE", 0)
    _ = capsys.readouterr()
    assert run(mods.parent) == 2
    (kept,) = _kept(mods)
    assert _contents(kept) == "old"
    assert str(kept) in capsys.readouterr().out


def test_puts_the_old_mod_back_when_somebody_stops_the_run(mods: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rename = Path.rename

    def stopped(path: Path, target: Path) -> Path:
        if target == mods / OURS and _contents(path) == "new":
            raise KeyboardInterrupt
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", stopped)
    with pytest.raises(KeyboardInterrupt):
        _ = run(mods.parent)
    assert _contents(mods / OURS) == "old"


def test_names_the_old_mod_when_it_is_stopped_after_the_new_one_stands(
    mods: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    rename = Path.rename

    def stopped(path: Path, target: Path) -> Path:
        moved = rename(path, target)
        if target == mods / OURS and _contents(target) == "new":
            raise KeyboardInterrupt
        return moved

    monkeypatch.setattr(Path, "rename", stopped)
    _ = capsys.readouterr()
    with pytest.raises(KeyboardInterrupt):
        _ = run(mods.parent)
    (kept,) = _kept(mods)
    assert str(kept) in capsys.readouterr().out


def _left_by_a_closed_window(mods: Path) -> Path:
    holding = mods / "canticle-old" / "1" / HITTITES
    holding.parent.mkdir(parents=True)
    _ = (mods / OURS).rename(holding)
    return holding


def test_puts_back_what_a_closed_window_left(mods: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _ = _left_by_a_closed_window(mods)

    def broken(*_: object) -> Path:
        raise OSError("no room")

    monkeypatch.setattr(install, "build", broken)
    assert run(mods.parent) == 2
    assert _contents(mods / OURS) == "old"


def test_says_where_an_old_mod_is_when_its_place_is_taken(mods: Path, capsys: pytest.CaptureFixture[str]) -> None:
    holding = _left_by_a_closed_window(mods)
    write(mods / OURS, ["info.json", "modes/drs/sounds/canticle_one.wem"], "unpacked since")
    _ = capsys.readouterr()
    assert run(mods.parent) == 0
    assert _contents(holding) == "old"
    assert str(holding) in capsys.readouterr().out


def test_clears_away_only_its_own_unfinished_builds(mods: Path) -> None:
    write(mods / "canticle-build-0a", ["canticle-work.txt", "0/half.txt"], "half")
    write(mods / "canticle-build-mine", ["notes.txt"], "mine")
    assert run(mods.parent) == 0
    assert not (mods / "canticle-build-0a").exists()
    assert (mods / "canticle-build-mine" / "notes.txt").is_file()


def _a_link(folder: Path) -> None:
    (folder / "linked").symlink_to(folder.parent.parent, target_is_directory=True)


def _a_closed_folder(folder: Path) -> None:
    write(folder, ["closed/notes.txt"], "mine")
    (folder / "closed").chmod(0)


@pytest.mark.skipif(os.name == "nt", reason="Windows makes no link and closes no folder like this")
@pytest.mark.parametrize("spoil", [_a_link, _a_closed_folder])
def test_refuses_what_it_cannot_look_into(spoil: Callable[[Path], None], mods: Path) -> None:
    spoil(mods / OURS)
    try:
        assert run(mods.parent) == 2
        assert _contents(mods / OURS) == "old"
    finally:
        if (mods / OURS / "closed").exists():
            (mods / OURS / "closed").chmod(0o700)


def test_the_folder_of_a_build_has_the_rights_of_any_folder(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """What `tempfile` makes is closed to others, on Windows too, and a mod that is moved out of it stays so."""
    seen: list[int] = []

    def build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        write(work / "mod" / missions[0].campaign, BUILT, "new")
        seen.append(work.parent.stat().st_mode)
        return work / "mod" / missions[0].campaign

    def closed(*_: object, **_named: object) -> str:
        raise AssertionError("a protected folder")

    monkeypatch.setattr(install, "build", build)
    monkeypatch.setattr(tempfile, "mkdtemp", closed)
    assert run(profile) == 0
    assert seen
