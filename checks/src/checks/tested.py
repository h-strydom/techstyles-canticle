"""TST-3 and CHK-5: the tests pass, and they run the lines that changed."""

import os
import re
import sys
import tempfile
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict, cast

from checks.commands import ToolFailedError, attempt_in, git, run, run_to_file, tool
from checks.context import Context
from checks.dependencies import package_folders
from checks.problem import Problem
from checks.settings import MIN_CHANGED_LINES_TESTED

RULE = "TST-3"
FAILED = re.compile(r"^(?:FAILED|ERROR) (?P<path>.+?\.py)(?:::(?P<name>.+?))?(?: - .*)?$", re.MULTILINE)
NO_TESTS_FOUND = 5
SHOWN_LINES = 10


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
    return clean | own | {"GIT_CONFIG_GLOBAL": str(settings), "GIT_CONFIG_NOSYSTEM": "1"}


def _run_tests(context: Context, package: str, coverage: list[str], data: Path) -> list[Problem]:
    """Run the tests of one package. Each has its own run, so that two packages may use the same file names."""
    pytest = ["pytest", "-c", "pyproject.toml", "--rootdir", ".", "-q", "-rfE", package]
    command = [sys.executable, "-m", "coverage", "run", *coverage, "-m", *pytest]
    code, printed, errors = attempt_in(_environment(data), command, context.repository)
    if code in {0, NO_TESTS_FOUND}:
        return []
    failed = list(FAILED.finditer(printed))
    if not failed:
        raise ToolFailedError(f"pytest stopped with code {code} in {package}:\n{printed}{errors}")
    text = "This test fails: {}. Run: uv run pytest {}"
    return [
        Problem(match["path"], 1, RULE, text.format(match["name"] or "the file does not load", match["path"]))
        for match in failed
    ]


def _run_all(context: Context, packages: list[str], coverage: list[str], folder: Path) -> list[Problem]:
    """Run the packages at the same time, each with its own file for the coverage. All of them run to their end."""
    files = [folder / str(number) / "data" for number in range(len(packages))]
    for file in files:
        file.parent.mkdir()
    with ThreadPoolExecutor(len(packages)) as pool:
        runs = [
            pool.submit(_run_tests, context, package, coverage, file)
            for package, file in zip(packages, files, strict=True)
        ]
    broken = [str(error) for each in runs if (error := each.exception())]
    failures = [failure for each in runs if not each.exception() for failure in each.result()]
    if broken:
        raise ToolFailedError("\n".join([*broken, *(f"{one.path}: {one.message}" for one in failures)]))
    if not failures:
        together = [sys.executable, "-m", "coverage", "combine", coverage[0], *map(str, filter(Path.exists, files))]
        _ = run(together, context.repository, COVERAGE_FILE=str(folder / "data"))
    return failures


def check(context: Context) -> Iterator[Problem]:
    """Run all tests once, and look at the changed lines when they pass."""
    packages = sorted(folder for folder in package_folders(context) if context.tree.has(f"{folder}/src"))
    if not packages:
        return
    # A file that no test imports counts too, because every code folder is named here.
    settings = "--rcfile=pyproject.toml"
    coverage = [settings, f"--source={','.join(f'{package}/src' for package in packages)}"]
    with tempfile.TemporaryDirectory() as folder:
        data, report = Path(folder) / "data", Path(folder) / "coverage.xml"
        failures = _run_all(context, packages, coverage, Path(folder))
        yield from failures
        if not failures:
            command = [sys.executable, "-m", "coverage", "xml", settings, "-o", str(report)]
            _ = run(command, context.repository, COVERAGE_FILE=str(data))
            yield from _untested_lines(context, base_of_the_change(context.repository), report)
