"""The words on the command line, on a made-up user folder."""

from pathlib import Path

import pytest
from made_home import EGYPT, HITTITES

from canticle import command
from ror_missions import install
from ror_missions.cursor import UnreadableError


def _mods(profile: Path) -> list[str]:
    local = profile / "mods" / "local"
    return sorted(path.name for path in local.iterdir()) if local.is_dir() else []


def _said(capsys: pytest.CaptureFixture[str], *words: str) -> tuple[int, str]:
    _ = capsys.readouterr()
    code = command.main(list(words))
    shown = capsys.readouterr()
    return code, shown.out + shown.err


def _line(text: str, title: str) -> str:
    return next(line for line in text.splitlines() if title in line)


def test_install_status_and_remove_ask_nothing(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _said(capsys, "install", "egypt", "yamato")[0] == 0
    assert [name.partition(",")[0] for name in _mods(profile)] == [EGYPT, "Yamato"]
    _, shown = _said(capsys, "status")
    assert "812" in _line(shown, EGYPT)
    assert "not installed" not in _line(shown, EGYPT)
    assert "not installed" in _line(shown, "Glory of Greece")
    assert _said(capsys, "remove", "Ascent", "of", "Egypt")[0] == 0
    assert [name.partition(",")[0] for name in _mods(profile)] == ["Yamato"]
    assert _said(capsys, "remove", "--all")[0] == 0
    assert _mods(profile) == []


def test_all_is_the_finished_ones_and_not_the_published(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _said(capsys, "install", "--all")[0] == 0
    assert EGYPT in _mods(profile)
    assert HITTITES not in _mods(profile)
    assert _said(capsys, "install", "all", "hittites")[0] == 0
    assert HITTITES in _mods(profile)


@pytest.mark.parametrize("words", [["--dry-run", "install", "egypt"], ["install", "egypt", "--dry-run"]])
def test_a_dry_run_changes_nothing(words: list[str], profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, shown = _said(capsys, *words)
    assert code == 0
    assert EGYPT in shown
    assert _mods(profile) == []


@pytest.mark.parametrize("word", ["install", "remove"])
def test_without_a_name_it_says_which_there_are(word: str, profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, shown = _said(capsys, word)
    assert code == 2
    assert EGYPT in shown
    assert _mods(profile) == []


def test_an_unknown_name_changes_nothing(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, shown = _said(capsys, "install", "egypt", "hitites")
    assert code == 2
    assert "Hittites" in shown
    assert _mods(profile) == []


def test_while_the_game_runs_nothing_is_changed(
    profile: Path, runs: list[bool], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _said(capsys, "install", "egypt")[0] == 0
    scenario = profile / "resources" / "_common" / "scenario" / "mine.aoe2scenario"
    scenario.parent.mkdir(parents=True)
    _ = scenario.write_bytes(b"x")
    runs[0] = True
    for words in (["install", "yamato"], ["remove", "egypt"], ["clear"]):
        assert _said(capsys, *words)[0] == 2
    assert _mods(profile) == [EGYPT]
    assert scenario.is_file()
    assert "running" in _said(capsys, "status")[1]


def test_no_game_found_is_said(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def nowhere(_: Path | None) -> Path:
        raise UnreadableError("not found on this PC: --game FOLDER")

    monkeypatch.setattr(install, "find_game", nowhere)
    code, shown = _said(capsys, "install", "egypt")
    assert code == 2
    assert "--game" in shown
    assert _mods(profile) == []


def test_without_a_profile_the_status_still_comes(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    profile.rmdir()
    code, shown = _said(capsys, "status")
    assert code == 0
    assert "Start the game once" in shown
    assert _said(capsys, "install", "egypt")[0] == 2


def test_of_several_profiles_the_named_one_is_taken(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    other = profile.parent / "222"
    other.mkdir()
    assert "--profile" in _said(capsys, "status")[1]
    assert _said(capsys, "install", "egypt", "--profile", "222")[0] == 0
    assert _mods(other) == [EGYPT]
    assert _mods(profile) == []


def test_clear_asks_once_and_put_back_brings_it_back(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    scenario = profile / "resources" / "_common" / "scenario" / "mine.aoe2scenario"
    scenario.parent.mkdir(parents=True)
    _ = scenario.write_bytes(b"x")
    asked: list[str] = []

    def yes(question: str) -> str:
        asked.append(question)
        return "yes"

    monkeypatch.setattr("builtins.input", yes)
    code, shown = _said(capsys, "clear", "scenarios", "banks")
    assert (code, len(asked), scenario.is_file()) == (0, 1, False)
    assert "uv run --package canticle canticle put-back" in shown
    assert _said(capsys, "put-back")[0] == 0
    assert scenario.is_file()
    assert len(asked) == 1


def test_a_kind_is_forgiven_and_an_unknown_one_refused(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _said(capsys, "clear", "Data-Mods", "--dry-run")[0] == 0
    code, shown = _said(capsys, "clear", "scenaros")
    assert code == 2
    assert "scenarios" in shown
    assert not (profile / "canticle-cleared").exists()


def test_without_a_terminal_there_is_no_menu(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, shown = _said(capsys)
    assert code == 0
    assert EGYPT in shown
    assert "--help" in shown
    assert _mods(profile) == []


def test_ctrl_c_leaves_with_a_word_about_putting_back(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def stop(question: str) -> str:
        raise KeyboardInterrupt(question)

    scenario = profile / "resources" / "_common" / "scenario" / "mine.aoe2scenario"
    scenario.parent.mkdir(parents=True)
    _ = scenario.write_bytes(b"x")
    monkeypatch.setattr("builtins.input", stop)
    code, shown = _said(capsys, "clear")
    assert code == 130
    assert "put-back" in shown
    assert scenario.is_file()


def test_dev_lists_the_commands_and_runs_none(capsys: pytest.CaptureFixture[str]) -> None:
    code, shown = _said(capsys, "dev")
    assert code == 0
    assert "uv run check" in shown
