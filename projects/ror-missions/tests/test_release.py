"""How Unreleased gets the number of the version that the owner will take."""

from datetime import date
from pathlib import Path

import pytest
from made_repo import commit, git

from ror_missions.changelog import CHANGELOG
from ror_missions.release import ReleaseError, misnumbered, release

DAY = date(2027, 1, 2)
TEXT = "# Changelog\n\n## Unreleased\n\n### Added\n\n- Fish.\n"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A branch for work, one commit ahead of main, far enough in that its numbers are checked."""
    _ = git(tmp_path, "init", "--quiet", "--initial-branch=main")
    _ = commit(tmp_path, {CHANGELOG: "# Changelog\n"})
    _ = git(tmp_path, "switch", "--quiet", "-c", "work")
    _ = commit(tmp_path, {CHANGELOG: TEXT})
    return tmp_path


def _merge_into_main(root: Path) -> int:
    _ = git(root, "switch", "--quiet", "main")
    _ = git(root, "merge", "--quiet", "--no-ff", "-m", "Merge", "work")
    return int(git(root, "rev-list", "--count", "HEAD"))


def _released(root: Path) -> int:
    number = release(root, DAY)
    assert f"## Unreleased\n\n## {number} - 2027-01-02\n\n### Added" in (root / CHANGELOG).read_text(encoding="utf-8")
    return number


def test_the_number_is_that_of_the_merge_into_main(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ror_missions.release.FIRST_CHECKED", 0)
    number = _released(root)
    assert misnumbered(root) is None
    _ = git(root, "commit", "--quiet", "-am", "release")
    assert misnumbered(root) is None
    assert _merge_into_main(root) == number
    assert misnumbered(root) is None
    _ = commit(root, {})
    assert misnumbered(root) is None


def test_a_commit_after_the_release_makes_the_number_wrong(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ror_missions.release.FIRST_CHECKED", 0)
    _ = _released(root)
    _ = git(root, "commit", "--quiet", "-am", "release")
    _ = commit(root, {})
    assert misnumbered(root)
    _ = _merge_into_main(root)
    assert misnumbered(root)


def test_a_number_above_the_commits_there_are_is_refused(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ror_missions.release.FIRST_CHECKED", 0)
    _ = (root / CHANGELOG).write_text(TEXT.replace("## Unreleased", "## Unreleased\n\n## 90 - 2027-01-02"), "utf-8")
    assert misnumbered(root)


@pytest.mark.parametrize("why", ["on main", "behind main", "not committed", "nothing to release"])
def test_it_refuses_where_the_number_would_be_wrong(root: Path, why: str) -> None:
    if why == "on main":
        _ = git(root, "switch", "--quiet", "main")
    elif why == "behind main":
        _ = git(root, "switch", "--quiet", "main")
        _ = commit(root, {})
        _ = git(root, "switch", "--quiet", "work")
    elif why == "not committed":
        _ = (root / CHANGELOG).write_text(TEXT + "- More.\n", "utf-8")
    else:
        _ = commit(root, {CHANGELOG: "# Changelog\n\n## Unreleased\n"})
    before = (root / CHANGELOG).read_text(encoding="utf-8")
    with pytest.raises(ReleaseError):
        _ = release(root, DAY)
    assert (root / CHANGELOG).read_text(encoding="utf-8") == before
