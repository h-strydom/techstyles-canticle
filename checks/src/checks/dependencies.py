"""LAY-7 and PY-5: a package declares what it imports, and nothing else. The program deptry compares them."""

import json
import tempfile
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.problem import Problem
from checks.settings import STARTED_AS_COMMANDS

RULE = "LAY-7"
PACKAGE_FILE = "pyproject.toml"


class _Error(TypedDict):
    code: str
    message: str


class _Location(TypedDict):
    file: str
    line: int | None


class _Finding(TypedDict):
    error: _Error
    location: _Location


def package_folders(context: Context) -> set[str]:
    """Return the folders of our Python packages."""
    files = (PurePosixPath(path) for path, _ in context.tree.ours(PACKAGE_FILE))
    return {file.parent.as_posix() for file in files if file.name == PACKAGE_FILE} - {"."}


def _check_package(context: Context, folder: str) -> Iterator[Problem]:
    with tempfile.TemporaryDirectory() as reports:
        report = Path(reports) / "report.json"
        programs = "|".join(STARTED_AS_COMMANDS.get(folder, ()))
        command = [
            *(tool("deptry"), "src", "--exclude", "^$", "--no-ansi", "--json-output", str(report)),
            *(("--per-rule-ignores", f"DEP002={programs}") if programs else ()),
        ]
        _ = run(command, context.tree.root / folder, fine=(0, 1))
        findings = cast("list[_Finding]", json.loads(report.read_text(encoding="utf-8")))
    for finding in findings:
        path = PurePosixPath(folder) / Path(finding["location"]["file"]).as_posix()
        message = f"{finding['error']['message']} (deptry {finding['error']['code']}). Correct {folder}/{PACKAGE_FILE}."
        yield Problem(path.as_posix(), finding["location"]["line"] or 1, RULE, message)


def _place(path: str, folders: set[str]) -> str | None:
    """Return what is wrong with the place of a Python file."""
    parents = [parent.as_posix() for parent in PurePosixPath(path).parents]
    package = next((parent for parent in parents if parent in folders), None)
    if package is None:
        return f"This file is in no package, so nothing declares what it needs. Put it beside a {PACKAGE_FILE}."
    if not path.startswith((f"{package}/src/", f"{package}/tests/")):
        return f"Move this file to {package}/src/ or tests/. The checks on imports and coverage look only there."
    return None


def check(context: Context) -> Iterator[Problem]:
    """Check each package, and that no Python stands outside src/ and tests/."""
    folders = package_folders(context)
    for path, _ in context.tree.ours(".py"):
        wrong = _place(path, folders)
        if wrong:
            yield Problem(path, 1, "PY-5", wrong)
    for folder in sorted(folders):
        if context.tree.has(f"{folder}/src"):
            yield from _check_package(context, folder)
