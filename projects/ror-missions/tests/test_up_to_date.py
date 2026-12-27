"""A second install builds only what differs, and `git take` never fails over it."""

from pathlib import Path

import pytest
from made_mods import BUILT, HITTITES, build_writes, built_from, files_of, run, write

from ror_missions import command, install
from ror_missions.installed import MARKER


@pytest.fixture
def mod(profile: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Our mod, installed and up to date. Any further build is an error."""
    build_writes(monkeypatch, "same", BUILT)
    assert run(profile) == 0

    def no_build(*_: object) -> Path:
        pytest.fail("it was built again")

    monkeypatch.setattr(install, "build", no_build)
    return profile / "mods" / "local" / HITTITES


@pytest.mark.parametrize("more", [[], ["--after-take"], ["--dry-run"]])
def test_leaves_a_mod_that_is_up_to_date(
    more: list[str], mod: Path, profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = files_of(profile)
    _ = capsys.readouterr()
    assert run(profile, *more) == 0
    assert files_of(profile) == before
    assert f"{mod.name}: already up to date" in capsys.readouterr().out


def test_says_up_to_date_while_the_game_runs(
    mod: Path, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(install, "game_runs", lambda: True)
    _ = capsys.readouterr()
    assert run(profile, "--after-take") == 0
    said = capsys.readouterr().out
    assert mod.name in said
    assert "Close" not in said


def _missing(mod: Path) -> None:
    _ = (mod / BUILT[0]).rename(mod.parent.parent / "aside")


def _changed(mod: Path) -> None:
    write(mod, BUILT[:1], "mine")


def _from_before(mod: Path) -> None:
    """A marker of the version before this one says nothing about what it was built from."""
    text = (mod / MARKER).read_text(encoding="utf-8")
    _ = (mod / MARKER).write_text(text.replace('"inputs"', '"other"'), encoding="utf-8")


@pytest.mark.parametrize("spoil", [_missing, _changed, _from_before])
def test_builds_again_what_is_not_as_we_made_it(
    spoil: object, mod: Path, profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert callable(spoil)
    _ = spoil(mod)
    build_writes(monkeypatch, "same", BUILT)
    assert run(profile) == 0
    assert [(mod / name).read_text(encoding="utf-8") for name in BUILT] == ["same"] * len(BUILT)
    assert '"inputs": "same"' in (mod / MARKER).read_text(encoding="utf-8")


@pytest.mark.usefixtures("mod")
def test_builds_again_when_something_that_it_is_built_from_differs(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    build_writes(monkeypatch, "newer")
    _ = capsys.readouterr()
    assert run(profile) == 0
    assert f"{HITTITES}: updated" in capsys.readouterr().out


def test_a_take_names_the_version_that_is_played_now(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(command, "news", lambda: ["Version 7."])
    monkeypatch.setattr(command, "remember_installed", lambda: "You play version 7 now.")
    assert run(profile, "--after-take") == 0
    said = capsys.readouterr().out.splitlines()
    assert (said[0], said[-1]) == ("Version 7.", "You play version 7 now.")


@pytest.mark.parametrize("problem", ["game", "added file", "no profile"])
def test_after_a_take_a_problem_is_one_line_and_no_failure(
    problem: str, mod: Path, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    built_from(monkeypatch, "newer")
    if problem == "game":
        monkeypatch.setattr(install, "game_runs", lambda: True)
    if problem == "added file":
        write(mod, ["my notes.txt"], "mine")
    if problem == "no profile":
        profile = profile / "nobody"
    before = files_of(mod)
    _ = capsys.readouterr()
    assert run(profile, "--after-take") == 0
    said = capsys.readouterr().out.splitlines()
    assert len(said) == 1
    assert "git take" in said[0]
    assert files_of(mod) == before


@pytest.mark.parametrize("more", [["--after-take"], []])
def test_a_bug_is_one_line_and_its_traceback_is_in_a_log(
    more: list[str],
    profile: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def broken(*_: object) -> list[str]:
        raise KeyError("lost word")

    monkeypatch.setattr(install, "inputs_of", broken)
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    assert run(profile, *more) == (0 if more else 2)
    printed = capsys.readouterr()
    told = [line for line in (printed.out + printed.err).splitlines() if "lost word" in line]
    assert len(told) == 1
    assert "Traceback" not in printed.out + printed.err
    (log,) = tmp_path.glob("*.log")
    assert str(log) in told[0]
    assert "Traceback" in log.read_text(encoding="utf-8")
