"""What `git take` says is new, in a made-up repository."""

from pathlib import Path

import pytest
from made_repo import commit, git

from ror_missions.changelog import CHANGELOG, KINDS, OLDER, UNRELEASED, sections
from ror_missions.news import TAKEN, news, printed, remember_installed, still_installed
from ror_missions.release import misnumbered

HEAD = "# Changelog\n\n- A rule, not a line.\n\n## Unreleased\n"
OLD = HEAD + "\n## 1 - 2027-01-01\n\n### Added\n\n- Rocks differ.\n"
ONE = "\n## 3 - 2027-01-03\n\n### Added\n\n- Fish are found.\n"
TWO = "\n## 2 - 2027-01-02\n\n### Fixed\n\n- Harbour: the harbour works.\n"
NEW = OLD.replace(HEAD, HEAD + ONE + TWO)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    _ = git(tmp_path, "init", "--quiet", "--initial-branch=main")
    _ = commit(tmp_path, {CHANGELOG: OLD})
    return tmp_path


def _take_from_here(root: Path) -> None:
    _ = git(root, "update-ref", TAKEN, "HEAD")


def test_a_take_prints_every_version_since_the_last_one_with_its_headings(root: Path) -> None:
    _take_from_here(root)
    _ = commit(root, {CHANGELOG: OLD.replace(HEAD, HEAD + TWO)})
    _ = commit(root, {CHANGELOG: NEW})
    told = news(root)
    assert told[0] == "Version 3. Your last `git take` was version 1. New:"
    assert [line for line in told[1:] if line] == [
        "## 3 - 2027-01-03",
        "### Added",
        "- Fish are found.",
        "## 2 - 2027-01-02",
        "### Fixed",
        "- Harbour: the harbour works.",
    ]
    assert _take_again(root) == ["Version 3. Nothing new since your last `git take`."]


def _take_again(root: Path) -> list[str]:
    return news(root)


def test_unreleased_lines_are_printed_too_and_reworded_old_ones_are_not(root: Path) -> None:
    _take_from_here(root)
    _ = commit(root, {CHANGELOG: OLD.replace("Rocks differ", "Rocks look different") + "\n"})
    _ = commit(root, {CHANGELOG: OLD.replace(HEAD, HEAD + "\n### Changed\n\n- Wolves bite.\n")})
    assert [line for line in news(root)[1:] if line] == ["## Unreleased", "### Changed", "- Wolves bite."]


def test_versions_in_older_files_are_printed_too(root: Path) -> None:
    _take_from_here(root)
    _ = commit(root, {CHANGELOG: HEAD + ONE, f"{OLDER}/old.md": "# Older\n" + TWO})
    _ = commit(root, {})
    told = news(root)
    assert told.index("## 3 - 2027-01-03") < told.index("## 2 - 2027-01-02")


def test_an_old_file_that_cannot_be_read_does_not_matter(root: Path) -> None:
    _ = (root / CHANGELOG).write_bytes(b"\xff\xfe not text")
    _ = git(root, "commit", "--quiet", "-am", "broken")
    _take_from_here(root)
    _ = commit(root, {CHANGELOG: NEW})
    assert "- Fish are found." in news(root)


def test_a_take_without_a_new_line_says_so(root: Path) -> None:
    _ = commit(root, {CHANGELOG: NEW})
    _ = commit(root, {})
    _take_from_here(root)
    _ = commit(root, {})
    assert news(root) == ["Version 4. Your last `git take` was version 3. Nothing new that you notice in the game."]


def test_the_first_time_it_tells_what_the_merge_brought(root: Path) -> None:
    _ = git(root, "update-ref", "ORIG_HEAD", "HEAD")
    head = commit(root, {CHANGELOG: NEW})
    assert "- Fish are found." in news(root)
    assert git(root, "rev-parse", TAKEN) == head


def test_a_line_about_a_published_campaign_says_that_the_online_mod_may_lack_it() -> None:
    lines = ["- Raid on Babylon: more.", "- Reign of the Hittites: more.", "- Vengeance: Raid on Babylon.", "- Fish."]
    text = "## Unreleased\n\n### Added\n\n" + "\n".join(lines) + "\n"
    said = [line for line in printed(sections(text)) if line.startswith("- ")]
    assert [line != given for line, given in zip(said, lines, strict=True)] == [True, True, False, False]


def test_a_failed_install_names_the_version_that_is_still_played(root: Path) -> None:
    assert not still_installed(root)
    assert remember_installed(root).startswith("You play version 1 now.")
    _ = commit(root, {CHANGELOG: NEW})
    assert still_installed(root) == "You still play version 1."


def test_a_take_after_work_that_was_thrown_away_names_only_the_version(root: Path) -> None:
    """The place of the last take is no part of this history, so nobody can say what is new since then."""
    start = git(root, "rev-parse", "HEAD")
    _ = git(root, "update-ref", TAKEN, commit(root, {CHANGELOG: NEW}))
    _ = git(root, "update-ref", "HEAD", start)
    assert news(root) == ["Version 1."]


def test_a_folder_without_git_remembers_nothing(tmp_path: Path) -> None:
    assert not remember_installed(tmp_path)
    assert not still_installed(tmp_path)


def test_a_copy_that_never_merged_says_nothing(root: Path) -> None:
    assert news(root) == []


def _our_files() -> list[Path]:
    project = Path(__file__).parents[1]
    return [project / "CHANGELOG.md", *sorted((project / "changelog").glob("*.md"))]


def test_every_line_of_our_changelog_is_short_and_stands_under_a_version_and_a_kind() -> None:
    numbers: list[int] = []
    for file in _our_files():
        section = kind = ""
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                section, kind = line.removeprefix("## "), ""
                if section != UNRELEASED:
                    numbers.append(int(section.split(" - ")[0]))
            elif line.startswith("### "):
                kind = line.removeprefix("### ")
                assert kind in KINDS, f"{file.name}: {line}"
            elif line.startswith("- ") and section:
                assert kind, f"{file.name}: {line}"
                assert len(line.split()) <= 30, f"Too long for one line of a changelog: {line}"
            elif line.startswith("- "):
                assert file.name == "CHANGELOG.md", line  # The rules on top of the file.
    assert len(numbers) == len(set(numbers))


def test_the_newest_version_of_our_changelog_is_one_that_can_be_taken() -> None:
    assert misnumbered() is None
