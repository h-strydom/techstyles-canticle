"""The tests run in several processes, and the check still reports what one process did."""

import os
from pathlib import Path

import pytest

from checks import machine, tested
from checks.commands import ToolFailedError
from checks.problem import Problem
from checks.tested import check
from repo import Repo, everything

TESTS = "tools/scenarios/tests"
READER = "tools/scenarios/src/scenarios/reader.py"
UNTESTED = '\n\ndef last_word(line: str) -> str:\n    """Return the last word of a line."""\n    words = line.split()\n'
SAYS_WHERE = """import os
from pathlib import Path


def test_where() -> None:
    _ = Path({place!r}).write_text(str(os.getpid()), encoding="utf-8")
"""


def _found(repo: Repo) -> list[Problem]:
    return list(check(everything(repo)))


def test_the_files_of_one_package_run_in_processes_of_their_own(repo: Repo, tmp_path: Path) -> None:
    places = [tmp_path / "one", tmp_path / "two"]
    for place in places:
        repo.write(f"{TESTS}/test_{place.name}.py", SAYS_WHERE.format(place=place.as_posix()))
    assert _found(repo) == []
    assert len({place.read_text(encoding="utf-8") for place in places}) == 2


def test_every_failing_file_is_reported_in_the_order_of_the_paths(repo: Repo) -> None:
    for name in ("test_b", "test_a"):
        repo.write(f"{TESTS}/{name}.py", "def test_wrong() -> None:\n    assert not 1\n")
    assert [problem.path for problem in _found(repo)] == [f"{TESTS}/test_a.py", f"{TESTS}/test_b.py"]


def test_a_failing_test_is_reported_with_its_reason(repo: Repo) -> None:
    wrong = (
        "def test_wrong() -> None:\n    assert not 1\n\n\ndef test_gone() -> None:\n    raise OSError(22, 'a name')\n"
    )
    repo.write(f"{TESTS}/test_two.py", wrong)
    texts = [problem.message for problem in _found(repo)]
    assert ["assert not 1" in texts[0], "OSError: [Errno 22] a name" in texts[1]] == [True, True]


def test_one_process_that_crashes_stops_the_check(repo: Repo) -> None:
    repo.write(f"{TESTS}/test_crash.py", "import os\n\n\ndef test_gone() -> None:\n    os._exit(3)\n")
    with pytest.raises(ToolFailedError, match="test_crash"):
        _ = _found(repo)


def test_a_changed_line_that_no_process_runs_is_reported(repo: Repo) -> None:
    repo.write(READER, (repo.root / READER).read_text(encoding="utf-8") + UNTESTED + "    return words[-1]\n")
    repo.write(f"{TESTS}/test_other.py", "def test_nothing() -> None:\n    assert True\n")
    assert [(problem.path, problem.rule) for problem in _found(repo)] == [(READER, "TST-3")]


def test_lines_that_any_process_runs_count(repo: Repo) -> None:
    repo.write(READER, (repo.root / READER).read_text(encoding="utf-8") + UNTESTED + "    return words[-1]\n")
    repo.write(
        f"{TESTS}/test_last.py",
        "from scenarios.reader import last_word\n\n\n"
        + 'def test_last() -> None:\n    assert last_word("a b") == "b"\n',
    )
    assert _found(repo) == []


@pytest.mark.parametrize(("cores", "free", "processes"), [(12, 64, 8), (12, 3, 3), (2, 64, 2), (8, 0, 1)])
def test_a_process_for_each_core_as_far_as_the_memory_goes(
    cores: int, free: int, processes: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    memory = tmp_path / "meminfo"
    _ = memory.write_text(f"MemTotal: 99 kB\nMemAvailable:   {free * 1024**2} kB\n", encoding="utf-8")
    monkeypatch.setattr(machine, "MEMORY_LIST", memory)
    monkeypatch.setattr("os.process_cpu_count", lambda: cores)
    monkeypatch.setattr("sys.platform", "linux")
    assert machine.process_limit() == processes


def test_this_computer_says_how_many_processes_it_takes() -> None:
    assert 1 <= machine.process_limit() <= (os.process_cpu_count() or 1)


def test_a_process_that_leaves_early_and_says_all_is_well_stops_the_check(repo: Repo) -> None:
    repo.write(f"{TESTS}/test_gone.py", "import os\n\n\ndef test_gone() -> None:\n    os._exit(0)\n")
    with pytest.raises(ToolFailedError, match="test_gone"):
        _ = _found(repo)


def test_a_test_file_without_tests_is_fine(repo: Repo) -> None:
    repo.write(f"{TESTS}/test_empty.py", "")
    assert _found(repo) == []


def test_a_process_that_takes_too_much_memory_is_reported(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    if not Path("/proc/self/status").is_file():
        pytest.skip("Only Linux says how much a process took.")
    monkeypatch.setattr(tested, "TEST_PROCESS_MEMORY", 1024**2)
    assert [(problem.path, problem.rule) for problem in _found(repo)] == [(f"{TESTS}/test_reader.py", "TST-3")]
