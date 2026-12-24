"""PY-2: all Python has types. The program basedpyright checks them."""

import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.problem import Problem


class _Position(TypedDict):
    line: int


class _Range(TypedDict):
    start: _Position


class _Finding(TypedDict):
    file: str
    message: str
    range: NotRequired[_Range]
    rule: NotRequired[str]


class _Report(TypedDict):
    generalDiagnostics: list[_Finding]


def check(context: Context) -> Iterator[Problem]:
    """Report errors and warnings alike."""
    if not any(True for _ in context.tree.ours(".py")):
        return
    command = [
        tool("basedpyright"),
        "--outputjson",
        "--project",
        "pyproject.toml",
        "--pythonpath",
        sys.executable,
    ]
    report = cast("_Report", json.loads(run(command, context.tree.root, fine=(0, 1))))
    root = context.tree.root.resolve()
    for finding in report["generalDiagnostics"]:
        path = Path(finding["file"]).resolve().relative_to(root).as_posix()
        line = finding["range"]["start"]["line"] + 1 if "range" in finding else 1
        message = " ".join(finding["message"].split()).rstrip(".")
        rule = "CHK-4" if finding.get("rule") == "reportUnnecessaryTypeIgnoreComment" else "PY-2"
        yield Problem(path, line, rule, f"{message} (basedpyright {finding.get('rule', 'error')}).")
