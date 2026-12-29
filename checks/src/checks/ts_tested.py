"""TST-3 for TypeScript: the tests pass, and vitest says which lines they ran."""

from collections.abc import Iterator
from pathlib import Path
from typing import TypedDict, cast

from checks import node
from checks.commands import ToolFailedError, git, run_to_file
from checks.context import Context
from checks.machine import process_limit
from checks.problem import Problem
from checks.script_imports import package_names
from checks.source import SCRIPTS, STYLES

RULE = "TST-3"
RAN = frozenset({"passed", "failed"})
REPORT = "results.json"
LINES = "lcov.info"
PACKAGE_FILES = frozenset({"package.json", "package-lock.json", ".npmrc"})


def needs_node(context: Context, base: str) -> bool:
    """Say whether the tests need the packages: there is TypeScript, or the change touches a package file."""
    if any(True for _ in context.tree.ours(*SCRIPTS, *STYLES)):
        return True
    changed = git(context.repository, "diff", "--name-only", "-z", base).split("\0")
    new = git(context.repository, "ls-files", "--others", "--exclude-standard", "-z").split("\0")
    return any(path.rpartition("/")[2] in PACKAGE_FILES for path in (*changed, *new))


class _Assertion(TypedDict):
    status: str
    fullName: str


class _Suite(TypedDict):
    name: str
    status: str
    message: str
    assertionResults: list[_Assertion]


class _Results(TypedDict):
    success: bool
    testResults: list[_Suite]


def _failures(context: Context, results: _Results) -> Iterator[Problem]:
    root = context.repository.resolve()
    for suite in results["testResults"]:
        path = Path(suite["name"]).resolve().relative_to(root).as_posix()
        for each in suite["assertionResults"]:
            if each["status"] not in RAN:  # TST-6, however the test was switched off.
                yield Problem(path, 1, "TST-6", f"This test did not run: {each['fullName']}")
        if suite["status"] == "passed":
            continue
        failed = [each["fullName"] for each in suite["assertionResults"] if each["status"] == "failed"]
        for name in failed or [f"the file does not load: {suite['message']}"]:
            yield Problem(path, 1, RULE, f"This test fails: {name}")


def run_tests(context: Context, folder: Path) -> tuple[list[Problem], Path | None]:
    """Run all TypeScript tests, and give the failures and the file with the lines that ran."""
    packages = sorted(package_names(context).values())
    if not packages or not any(True for _ in context.tree.ours(*SCRIPTS)):
        return [], None
    report = folder / REPORT
    command = node.command(
        context.repository,
        "vitest/vitest.mjs",
        *("run", "--root", ".", "--passWithNoTests", "--allowOnly=false", f"--maxWorkers={process_limit()}"),
        *("--reporter=json", f"--outputFile={report}"),
        *("--coverage.enabled", "--coverage.provider=v8", "--coverage.reporter=lcovonly"),
        f"--coverage.reportsDirectory={folder / 'coverage'}",
        *(f"--coverage.include={package}/src/**/*.{{ts,tsx}}" for package in packages),
    )
    results = cast("_Results", run_to_file(command, context.repository, report, fine=(0, 1)))
    failures = list(_failures(context, results))
    if not results["success"] and not failures:
        raise ToolFailedError("vitest failed without saying which test.")
    return failures, None if failures else folder / "coverage" / LINES
