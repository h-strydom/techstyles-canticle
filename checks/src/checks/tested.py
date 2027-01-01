"""TST-3 and CHK-5: the tests pass, and they run the lines that changed."""

import os
import re
import sys
import tempfile
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict, cast

from checks import node
from checks.commands import ToolFailedError, attempt_in, git, run, run_to_file, tool
from checks.context import Context
from checks.dependencies import package_folders
from checks.machine import process_limit
from checks.passed import Passed
from checks.peak import PEAK
from checks.problem import Problem
from checks.settings import MIN_CHANGED_LINES_TESTED, TEST_PROCESS_MEMORY
from checks.ts_tested import needs_node, run_tests

RULE = "TST-3"
FAILED = re.compile(r"^(?:FAILED|ERROR) (?P<path>.+?\.py)(?:::(?P<name>.+?))?(?: - .*)?$", re.MULTILINE)
TEST_FILE = re.compile(r"(?:^|/)(?:test_[^/]*|[^/]*_test)\.py$")  # The names by which pytest finds tests.
NO_TESTS_FOUND = 5
SHOWN_LINES = 10
LONGEST_REASON = 200


class _File(TypedDict):
    violation_lines: list[int]


class _Report(TypedDict):
    src_stats: dict[str, _File]
    total_num_lines: int
    total_num_violations: int


def _exists(repository: Path, name: str) -> bool:
    return bool(git(repository, "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}", fine=(0, 1)).strip())


def base_of_the_change(repository: Path) -> str:
    """Return the commit to compare with: where the branch left main, or on main the commit before the last merge."""
    main = next((name for name in ("refs/heads/main", "refs/remotes/origin/main") if _exists(repository, name)), None)
    if main is None:
        raise ToolFailedError("There is no branch main here to compare the changes with. Run: git fetch origin main")
    base = git(repository, "merge-base", main, "HEAD").strip()
    if base != git(repository, "rev-parse", "HEAD").strip():
        return base
    return "HEAD^1" if _exists(repository, "HEAD^1") else "HEAD"


def _untested_lines(context: Context, base: str, coverage_file: Path) -> Iterator[Problem]:
    report_file = coverage_file.with_name("changed.json")
    command = [
        *(
            tool("diff-cover"),
            str(coverage_file),
            f"--compare-branch={base}",
            "--include-untracked",
            "--quiet",
        ),
        *("--format", f"json:{report_file}"),
    ]
    report = cast("_Report", run_to_file(command, context.repository, report_file))
    lines, missed = report["total_num_lines"], report["total_num_violations"]
    if (lines - missed) * 100 >= lines * MIN_CHANGED_LINES_TESTED:
        return
    percent = (lines - missed) * 100 // lines
    for path, file in report["src_stats"].items():
        if file["violation_lines"]:
            numbers = ", ".join(map(str, file["violation_lines"][:SHOWN_LINES]))
            more = " and more" if len(file["violation_lines"]) > SHOWN_LINES else ""
            text = (
                f"The tests run {percent}% of the changed lines, and {MIN_CHANGED_LINES_TESTED}% is needed."
                f" Here they miss line {numbers}{more}."
            )
            yield Problem(Path(path).as_posix(), file["violation_lines"][0], RULE, text)


def _environment(data: Path) -> dict[str, str]:
    """Keep git out of the tests: the repository that it names to its hooks, and the settings of this person.

    With them, a test that makes a repository of its own writes into the one that is checked.
    """
    settings = data.with_name("gitconfig")
    settings.touch()
    clean = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    own = {"PYTHONUTF8": "1", "COVERAGE_FILE": str(data), "PYTEST_ADDOPTS": ""}
    # This way of measuring finds the same lines, and the tests take about half as long with it.
    own["COVERAGE_CORE"] = "sysmon"
    return clean | own | {"GIT_CONFIG_GLOBAL": str(settings), "GIT_CONFIG_NOSYSTEM": "1"}


def _targets(context: Context, package: str) -> list[str]:
    """Give what each run of pytest gets: one test file, or the whole package when it has none."""
    files = [path for path in context.tree.files if path.startswith(f"{package}/") and TEST_FILE.search(path)]
    return files or [package]


def _too_large(target: str, data: Path) -> list[Problem]:
    peak = data.with_name(PEAK)
    took = int(peak.read_text(encoding="utf-8")) if peak.is_file() else 0
    if took <= TEST_PROCESS_MEMORY:
        return []
    text = f"The process of these tests took {took // 1024**2} MB, and {TEST_PROCESS_MEMORY // 1024**2} MB is the most."
    return [Problem(target, 1, RULE, f"{text} Keep less at once, or split the file.")]


def _reason(name: str | None, printed: str) -> str:
    """Give the first line in which pytest says why this test failed. On a far computer nobody can run it again."""
    place = re.escape((name or "").replace("::", "."))
    said = re.search(rf"^_+ (?:ERROR .* )?{place} _+$.*?^E +(?P<why>\S.*?)$", printed, re.MULTILINE | re.DOTALL)
    return f" It says: {said['why'][:LONGEST_REASON]}." if name and said else ""


def _run_tests(context: Context, target: str, coverage: list[str], data: Path) -> list[Problem]:
    """Run some tests. Each file has its own run, so that they can run at the same time."""
    pytest = [
        "pytest",
        "-c",
        "pyproject.toml",
        "--rootdir",
        ".",
        "-q",
        "-rfE",
        "-p",
        "checks.peak",
        "-p",
        "checks.recorder",
        target,
    ]
    command = [sys.executable, "-m", "coverage", "run", *coverage, "-m", *pytest]
    code, printed, errors = attempt_in(_environment(data), command, context.repository)
    if code in {0, NO_TESTS_FOUND}:
        # Coverage writes its file when the process ends as it should. A test can end it before, also with code 0.
        if not data.is_file():
            raise ToolFailedError(f"pytest left {target} before it was done, with code {code}:\n{printed}{errors}")
        return _too_large(target, data)
    failed = list(FAILED.finditer(printed))
    if not failed:
        raise ToolFailedError(f"pytest stopped with code {code} in {target}:\n{printed}{errors}")
    text = "This test fails: {}.{} Run: uv run pytest {}"
    return [
        Problem(
            match["path"],
            1,
            RULE,
            text.format(match["name"] or "the file does not load", _reason(match["name"], printed), match["path"]),
        )
        for match in failed
    ]


def _run_new(context: Context, target: str, coverage: list[str], data: Path, passed: Passed) -> list[Problem]:
    """Run some tests, and remember it when they pass."""
    found = _run_tests(context, target, coverage, data)
    if not found and data.is_file():
        passed.keep(target, data)
    return found


def _combine(context: Context, coverage: list[str], files: list[Path], folder: Path) -> None:
    """Add the coverage up, also of what was not run again, and name every code file that is here now."""
    empty = folder / "empty"
    script = folder / "empty.py"
    _ = script.write_text("", encoding="utf-8")
    command = [sys.executable, "-m", "coverage", "run", *coverage, str(script)]
    _ = run(command, context.repository, COVERAGE_FILE=str(empty))
    together = [sys.executable, "-m", "coverage", "combine", "--keep", coverage[0], *map(str, [empty, *files])]
    _ = run(together, context.repository, COVERAGE_FILE=str(folder / "data"))


def _run_all(context: Context, targets: list[str], coverage: list[str], folder: Path) -> list[Problem]:
    """Run the targets in several processes, each with its own file for the coverage. All of them run to their end.

    A target that passed before with the same files is not run again, and its coverage of then counts.
    """
    passed = Passed.of(context.repository, context.tree)
    before: dict[str, Path] = {}
    for number, target in enumerate(targets):
        if (data := passed.find(target)) is not None:
            before[target] = folder / f"before-{number}"
            _ = before[target].write_bytes(data)
    all_targets, targets = targets, [target for target in targets if target not in before]
    print(f"tests: {len(targets)} of {len(all_targets)} files can have changed")
    files = [folder / str(number) / "data" for number in range(len(targets))]
    for file in files:
        file.parent.mkdir()
    # A large file usually takes long, so it starts early and does not run alone at the end.
    largest_first = sorted(range(len(targets)), key=lambda n: -(context.repository / targets[n]).stat().st_size)
    with ThreadPoolExecutor(process_limit()) as pool:
        started = {n: pool.submit(_run_new, context, targets[n], coverage, files[n], passed) for n in largest_first}
    runs = [started[n] for n in range(len(targets))]
    broken = [str(error) for each in runs if (error := each.exception())]
    failures = [failure for each in runs if not each.exception() for failure in each.result()]
    if broken:
        raise ToolFailedError("\n".join([*broken, *(f"{one.path}: {one.message}" for one in failures)]))
    if not failures:
        _combine(context, coverage, [*before.values(), *files], folder)
    return failures


def _check_python(context: Context) -> Iterator[Problem]:
    packages = sorted(folder for folder in package_folders(context) if context.tree.has(f"{folder}/src"))
    if not packages:
        return
    # A file that no test imports counts too, because every code folder is named here.
    settings = "--rcfile=pyproject.toml"
    coverage = [settings, f"--source={','.join(f'{package}/src' for package in packages)}"]
    with tempfile.TemporaryDirectory() as folder:
        data, report = Path(folder) / "data", Path(folder) / "coverage.xml"
        targets = [target for package in packages for target in _targets(context, package)]
        failures = _run_all(context, targets, coverage, Path(folder))
        yield from failures
        if not failures:
            # With -i, as the coverage of an earlier pass may name a file that is gone now.
            command = [sys.executable, "-m", "coverage", "xml", "-i", settings, "-o", str(report)]
            _ = run(command, context.repository, COVERAGE_FILE=str(data))
            yield from _untested_lines(context, base_of_the_change(context.repository), report)


def check(context: Context) -> Iterator[Problem]:
    """Run the tests that the files of now can change, and look at the changed lines when they pass."""
    if context.tree.has("package-lock.json") and needs_node(context, base_of_the_change(context.repository)):
        node.install(context.repository)  # Before the test processes, which would else all install at once.
    yield from _check_python(context)
    with tempfile.TemporaryDirectory() as folder:
        failures, lines = run_tests(context, Path(folder))
        yield from failures
        if lines:
            yield from _untested_lines(context, base_of_the_change(context.repository), lines)
