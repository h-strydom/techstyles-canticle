"""Version and update, in a made-up repository."""

import subprocess
import sys
from pathlib import Path

import pytest

from canticle import checkout


def _git(root: Path, *words: str) -> str:
    settings = ["-c", "user.name=Nobody", "-c", "user.email=nobody@example.invalid"]
    done = subprocess.run(["git", *settings, *words], cwd=root, capture_output=True, text=True, check=True)
    return done.stdout.strip()


@pytest.fixture
def root(tmp_path: Path) -> Path:
    folder = tmp_path / "my copy"
    folder.mkdir()
    _ = _git(folder, "init", "--quiet", "--initial-branch=main")
    _ = _git(folder, "commit", "--quiet", "--allow-empty", "-m", "one")
    return folder


def test_names_the_version_and_a_newer_one_that_was_fetched(root: Path) -> None:
    assert "1" in checkout.summary(root)
    assert "update" not in checkout.summary(root)
    _ = _git(root, "commit", "--quiet", "--allow-empty", "-m", "two")
    _ = _git(root, "update-ref", checkout.THERE, "HEAD")
    _ = _git(root, "reset", "--quiet", "--hard", "HEAD^")
    said = checkout.summary(root)
    assert "Version 2" in said
    assert "update" in said


def test_a_folder_without_git_has_no_version(tmp_path: Path) -> None:
    assert "unknown" in checkout.summary(tmp_path)


def test_update_runs_git_take_and_says_so_when_there_is_none(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert checkout.update(dry_run=False, root=root) == 2
    assert "git pull" in capsys.readouterr().out
    _ = _git(root, "config", "alias.take", "tag taken")
    assert checkout.update(dry_run=True, root=root) == 0
    assert not _git(root, "tag")
    assert checkout.update(dry_run=False, root=root) == 0
    assert _git(root, "tag") == "taken"


def test_set_up_runs_the_check_and_a_dry_run_does_not(
    root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    ran: list[list[str]] = []

    def run(words: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        ran.append(words)
        return subprocess.CompletedProcess(words, 0)

    monkeypatch.setattr(subprocess, "run", run)
    assert checkout.set_up(dry_run=True, root=root) == 0
    assert not ran
    assert checkout.set_up(dry_run=False, root=root) == 0
    assert "--setup" in ran[0]
    assert "uv run" in capsys.readouterr().out


@pytest.mark.usefixtures("capfd")
def test_a_program_that_is_run_writes_to_the_console_itself(tmp_path: Path) -> None:
    # Through a pipe it would show a line only when it is whole, and no colours.
    piped = "import os, stat, sys; sys.exit(stat.S_ISFIFO(os.fstat(1).st_mode))"
    assert checkout._run([sys.executable, "-c", piped], tmp_path) == 0  # pyright: ignore[reportPrivateUsage] the one place that runs a program
