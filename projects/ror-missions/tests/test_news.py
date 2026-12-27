"""What `git take` says is new, in a made-up repository."""

import subprocess
from pathlib import Path

import pytest

from ror_missions.news import CHANGELOG, TAKEN, new_lines, news, remember_installed, still_installed

OLD = "## Not published yet\n\n### All missions\n\n- Rocks differ.\n\n### Ascent of Egypt\n\n- Trade works.\n"
NEW = OLD.replace("- Rocks", "- Fish are found.\n- Rocks") + "\n### Glory of Greece\n\n- The Spartans storm.\n"


def _git(root: Path, *words: str) -> str:
    who = ("-c", "user.name=a", "-c", "user.email=a@example.com", "-c", "core.hooksPath=none")
    return subprocess.run(["git", *who, *words], cwd=root, capture_output=True, check=True, text=True).stdout.strip()


def _commit(root: Path, text: str) -> str:
    file = root / CHANGELOG
    file.parent.mkdir(parents=True, exist_ok=True)
    _ = file.write_text(text, encoding="utf-8")
    _ = _git(root, "add", CHANGELOG)
    _ = _git(root, "commit", "--quiet", "--allow-empty", "-m", "a change")
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    _ = _git(tmp_path, "init", "--quiet")
    _ = _commit(tmp_path, OLD)
    return tmp_path


def test_only_new_lines_stand_under_their_part() -> None:
    told = ["", "All missions", "- Fish are found.", "", "Glory of Greece", "- The Spartans storm."]
    assert new_lines(OLD, NEW) == told


def test_a_line_that_moves_to_a_published_version_is_not_new() -> None:
    assert new_lines(OLD, OLD.replace("## Not published yet", "## Not published yet\n\n## 1.0, 2027-01-10")) == []


def test_the_first_time_it_tells_what_the_merge_brought(root: Path) -> None:
    _ = _git(root, "update-ref", "ORIG_HEAD", "HEAD")
    head = _commit(root, NEW)
    assert "- Fish are found." in news(root)
    assert _git(root, "rev-parse", TAKEN) == head


def test_each_take_tells_only_what_came_after_the_last(root: Path) -> None:
    _ = _git(root, "update-ref", TAKEN, "HEAD")
    _ = _commit(root, NEW)
    assert news(root)[0] == "Version 2. Your last `git take` was version 1. New:"
    assert news(root) == ["Version 2. Nothing new since your last `git take`."]
    _ = _commit(root, NEW)
    assert news(root) == ["Version 3. Your last `git take` was version 2. Nothing new that you notice in the game."]


def test_a_failed_install_names_the_version_that_is_still_played(root: Path) -> None:
    assert not still_installed(root)
    assert remember_installed(root).startswith("You play version 1 now.")
    _ = _commit(root, NEW)
    assert still_installed(root) == "You still play version 1."


def test_a_take_after_work_that_was_thrown_away_names_only_the_version(root: Path) -> None:
    """The place of the last take is no part of this history, so nobody can say what is new since then."""
    start = _git(root, "rev-parse", "HEAD")
    _ = _git(root, "update-ref", TAKEN, _commit(root, NEW))
    _ = _git(root, "update-ref", "HEAD", start)
    assert news(root) == ["Version 1."]


def test_a_folder_without_git_remembers_nothing(tmp_path: Path) -> None:
    assert not remember_installed(tmp_path)
    assert not still_installed(tmp_path)


def test_a_copy_that_never_merged_says_nothing(root: Path) -> None:
    assert news(root) == []


def test_our_changelog_can_be_read() -> None:
    ours = (Path(__file__).parents[1] / "CHANGELOG.md").read_text(encoding="utf-8")
    assert len(new_lines("", ours)) > 20
