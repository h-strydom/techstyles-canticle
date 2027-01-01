"""A test file that passed is run again only when something that it read changed."""

from pathlib import Path
from typing import final

import pytest

from checks.problem import Problem
from checks.tested import check
from repo import Repo, everything

TESTS = "tools/scenarios/tests"
READER = "tools/scenarios/src/scenarios/reader.py"
COUNTED = """from pathlib import Path
{imports}

def test_counted() -> None:
    place = Path({place!r})
    _ = place.write_text(place.read_text(encoding="utf-8") + "x" if place.is_file() else "x", encoding="utf-8")
    {more}
"""


@final
class Counted:
    """A test file that writes down each time that it runs."""

    def __init__(self, repo: Repo, place: Path) -> None:
        self.repo = repo
        self.place = place

    def write(self, more: str = "assert True", imports: str = "") -> None:
        """Put the test file there."""
        self.repo.write(
            f"{TESTS}/test_counted.py", COUNTED.format(place=self.place.as_posix(), more=more, imports=imports)
        )

    def check(self) -> list[Problem]:
        """Run the check on everything."""
        return list(check(everything(self.repo)))

    @property
    def runs(self) -> int:
        """How often the test ran."""
        return len(self.place.read_text(encoding="utf-8")) if self.place.is_file() else 0


@pytest.fixture
def counted(repo: Repo, tmp_path_factory: pytest.TempPathFactory) -> Counted:
    """Give a test file that counts its runs outside the repository."""
    return Counted(repo, tmp_path_factory.mktemp("count") / "runs")


def _again(counted: Counted) -> int:
    """Run the check once more, and say how often the test ran in it."""
    before = counted.runs
    assert counted.check() == []
    return counted.runs - before


def test_a_pass_counts_until_the_test_file_changes(counted: Counted) -> None:
    counted.write()
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.write("assert 1")
    assert _again(counted) == 1


def test_a_file_that_it_never_read_does_not_matter(counted: Counted) -> None:
    counted.write()
    assert _again(counted) == 1
    counted.repo.write("tools/scenarios/src/scenarios/other.py", '"""Nothing yet."""\n')
    counted.repo.write("notes.txt", "a note\n")
    assert _again(counted) == 0


def test_a_module_that_it_imports_matters(counted: Counted) -> None:
    counted.write('assert first_word("a b") == "a"', "\nfrom scenarios.reader import first_word\n")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write(READER, (counted.repo.root / READER).read_text(encoding="utf-8") + "\n\nSPARE = 1\n")
    assert _again(counted) == 1


def test_data_that_it_opens_and_folders_that_it_lists_matter(counted: Counted) -> None:
    counted.repo.write("tools/scenarios/data/one.txt", "1\n")
    folder = (counted.repo.root / "tools/scenarios/data").as_posix()
    counted.write(f"assert [each.read_text() for each in Path({folder!r}).iterdir()]")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("tools/scenarios/data/one.txt", "2\n")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("tools/scenarios/data/two.txt", "2\n")
    assert _again(counted) == 1


def test_a_file_that_was_looked_for_and_comes_later_matters(counted: Counted) -> None:
    place = (counted.repo.root / "late.txt").as_posix()
    counted.write(f"try:\n        _ = open({place!r}).read()\n    except OSError:\n        pass")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("late.txt", "here\n")
    assert _again(counted) == 1


def test_shared_settings_of_the_tests_that_come_later_matter(counted: Counted) -> None:
    counted.write()
    assert _again(counted) == 1
    counted.repo.write("tools/scenarios/conftest.py", '"""Shared."""\n')
    assert _again(counted) == 1


def test_after_another_program_every_file_matters(counted: Counted) -> None:
    counted.repo.write(".gitignore", "__pycache__/\n")
    counted.write('_ = subprocess.run([sys.executable, "-c", ""], check=True)', "import subprocess\nimport sys\n")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("notes.txt", "a note\n")
    assert _again(counted) == 1


def test_a_failure_is_never_remembered(counted: Counted) -> None:
    counted.write("assert not 1")
    assert [len(counted.check()), len(counted.check()), counted.runs] == [1, 1, 2]


def test_a_state_that_passed_before_counts_again(counted: Counted) -> None:
    counted.write()
    assert _again(counted) == 1
    counted.write("assert 1")
    assert _again(counted) == 1
    counted.write()
    assert _again(counted) == 0


def test_another_worktree_takes_over_the_pass_and_its_coverage(counted: Counted, tmp_path: Path) -> None:
    repo = counted.repo
    repo.write(READER, (repo.root / READER).read_text(encoding="utf-8") + "\n\ndef one() -> int:\n    return 1\n")
    counted.write("assert one() == 1", "\nfrom scenarios.reader import one\n")
    repo.commit()
    assert _again(counted) == 1
    other = tmp_path / "other"
    _ = repo.git("worktree", "add", "-q", "--detach", str(other))
    there = Counted(Repo(other), counted.place)
    assert _again(there) == 0


def test_new_code_that_no_test_runs_is_still_reported(counted: Counted) -> None:
    counted.write()
    assert _again(counted) == 1
    counted.repo.write(
        "tools/scenarios/src/scenarios/new.py", '"""New."""\n\n\ndef two() -> int:\n    """Give two."""\n    return 2\n'
    )
    assert [problem.rule for problem in counted.check()] == ["TST-3"]
    assert counted.runs == 1
