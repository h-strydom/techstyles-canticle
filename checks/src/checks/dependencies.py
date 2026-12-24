"""LAY-7: a package declares what it imports, and nothing else. The program deptry compares them."""

import json
import tempfile
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.problem import Problem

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


def _package_folders(context: Context) -> set[str]:
    files = (PurePosixPath(path) for path, _ in context.tree.ours(PACKAGE_FILE))
    return {file.parent.as_posix() for file in files if file.name == PACKAGE_FILE} - {"."}


def _check_package(context: Context, folder: str) -> Iterator[Problem]:
    with tempfile.TemporaryDirectory() as reports:
        report = Path(reports) / "report.json"
        code = "src" if context.tree.has(f"{folder}/src") else "."
        command = [tool("deptry"), code, "--no-ansi", "--json-output", str(report)]
        _ = run(command, context.tree.root / folder, fine=(0, 1))
        findings = cast("list[_Finding]", json.loads(report.read_text(encoding="utf-8")))
    for finding in findings:
        path = PurePosixPath(folder) / Path(finding["location"]["file"]).as_posix()
        message = f"{finding['error']['message']} (deptry {finding['error']['code']}). Correct {folder}/{PACKAGE_FILE}."
        yield Problem(path.as_posix(), finding["location"]["line"] or 1, RULE, message)


def check(context: Context) -> Iterator[Problem]:
    """Check each package, and that no Python stands outside a package."""
    folders = _package_folders(context)
    for path, _ in context.tree.ours(".py"):
        if not folders & {parent.as_posix() for parent in PurePosixPath(path).parents}:
            text = f"This file is in no package, so nothing declares what it needs. Put it beside a {PACKAGE_FILE}."
            yield Problem(path, 1, RULE, text)
    for folder in sorted(folders):
        yield from _check_package(context, folder)
