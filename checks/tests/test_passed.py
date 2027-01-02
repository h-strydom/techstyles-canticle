"""A test file that passed is run again only when something that it read changed."""

import sys
import tempfile
from pathlib import Path
from typing import final

import pytest

from checks import passed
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
    repo.write(".gitignore", "__pycache__/\n")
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


def _notes(counted: Counted) -> list[Path]:
    return list((counted.repo.root / ".git" / "canticle-passed").rglob("*.json"))


def test_a_code_file_that_goes_away_does_not_stop_the_check(counted: Counted) -> None:
    spare = "tools/scenarios/src/scenarios/spare.py"
    counted.repo.write(spare, '"""Spare."""\n')
    counted.write()
    counted.repo.commit()
    assert _again(counted) == 1
    counted.repo.remove(spare)
    counted.repo.write("tools/scenarios/src/scenarios/__init__.py", '"""One more line."""\n')
    assert counted.check() == []


def test_a_test_that_asks_git_runs_again_after_a_commit(counted: Counted) -> None:
    counted.write('_ = subprocess.run(["git", "--version"], check=True)', "import subprocess\n")
    counted.repo.commit()
    assert [_again(counted), _again(counted)] == [1, 0]
    _ = counted.repo.git("commit", "-q", "--allow-empty", "-m", "nothing new")
    assert _again(counted) == 1


def test_a_note_that_cannot_be_read_is_no_pass(counted: Counted) -> None:
    counted.write()
    assert _again(counted) == 1
    for note in _notes(counted):
        _ = note.write_text('{"system": ', encoding="utf-8")
    assert [_again(counted), _again(counted)] == [1, 0]


def test_a_pass_while_the_files_changed_is_not_remembered(counted: Counted) -> None:
    counted.repo.write("data.txt", "bad\n")
    place = (counted.repo.root / "data.txt").as_posix()
    repaired = f'_ = Path({place!r}).write_text("good\\n", encoding="utf-8")'
    counted.write(f'{repaired}\n    _ = subprocess.run(["git", "--version"], check=True)', "import subprocess\n")
    assert _again(counted) == 1
    counted.repo.write("data.txt", "bad\n")
    assert _again(counted) == 1


def test_a_folder_that_comes_later_matters(counted: Counted) -> None:
    place = (counted.repo.root / "late").as_posix()
    counted.write(f"_ = list(Path({place!r}).glob('*'))")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("late/one.txt", "1\n")
    assert _again(counted) == 1


def test_a_module_that_was_not_there_and_comes_later_matters(counted: Counted) -> None:
    counted.write("try:\n        import scenarios.late\n    except ImportError:\n        pass")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("tools/scenarios/src/scenarios/late.py", "")
    assert _again(counted) == 1


def test_a_program_counts_from_every_folder(counted: Counted) -> None:
    more = 'os.chdir(Path(__file__).parents[1])\n    _ = subprocess.run(["git", "--version"], check=True)'
    counted.write(more, "import os\nimport subprocess\n")
    assert _again(counted) == 1
    counted.repo.write("notes.txt", "a note\n")
    assert _again(counted) == 1


@pytest.mark.skipif(sys.platform == "win32", reason="Windows cannot split a process.")
def test_what_a_split_process_reads_matters(counted: Counted) -> None:
    counted.repo.write("data.txt", "1\n")
    place = (counted.repo.root / "data.txt").as_posix()
    more = (
        'with ProcessPoolExecutor(1, mp_context=get_context("fork")) as pool:\n'
        f"        assert pool.submit(Path({place!r}).read_text).result()"
    )
    counted.write(more, "from concurrent.futures import ProcessPoolExecutor\nfrom multiprocessing import get_context\n")
    assert [_again(counted), _again(counted)] == [1, 0]
    counted.repo.write("other.txt", "1\n")
    assert _again(counted) == 0
    counted.repo.write("data.txt", "2\n")
    assert _again(counted) == 1


def test_a_pass_that_cannot_be_kept_is_a_pass(counted: Counted, monkeypatch: pytest.MonkeyPatch) -> None:
    def full(_data: bytes, _place: Path) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(passed, "_put", full)
    counted.write()
    assert counted.check() == []
    assert counted.check() == []
    assert counted.runs == 2


def test_only_the_last_passes_are_kept(counted: Counted) -> None:
    for number in range(1, passed.KEPT + 3):
        counted.write(f"assert {number}")
        assert counted.check() == []
    folders = (counted.repo.root / ".git" / passed.FOLDER).iterdir()
    assert max(len(list(folder.glob("*.json"))) for folder in folders) == passed.KEPT


@pytest.mark.skipif(sys.platform == "win32", reason="Windows asks for a right to make a link.")
def test_a_temporary_folder_with_a_second_name_is_still_temporary(
    counted: Counted, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows gives it in a short form, and the tests open files by the long one."""
    other = tmp_path_factory.mktemp("names") / "short"
    other.symlink_to(Path(tempfile.gettempdir()).resolve(), target_is_directory=True)
    monkeypatch.setattr(tempfile, "tempdir", str(other))
    counted.write()
    assert _again(counted) == 1
    counted.write("assert 1")
    assert _again(counted) == 1
    counted.write()
    assert _again(counted) == 0
