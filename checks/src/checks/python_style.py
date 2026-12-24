"""PY-1, PY-3, PY-4, SIZ-2, SIZ-3 and CHK-4, all found by ruff."""

import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.problem import Problem

SETTINGS = "pyproject.toml"
BROKEN = "invalid-syntax"
FORMAT = "The format is not ours. Run: uv run ruff format"
RULES = (
    ("SIZ-2", re.compile(r"PLR0915")),
    ("SIZ-3", re.compile(r"C901")),
    ("PY-3", re.compile(r"D\d+")),
    ("PY-4", re.compile(r"BLE\d+|TRY\d+|B904|E722")),
    ("CHK-4", re.compile(r"RUF100|PGH\d+")),
)


class _Location(TypedDict):
    row: int


class _Finding(TypedDict):
    code: str | None
    filename: str
    location: _Location
    message: str


def _ruff(context: Context, *what: str) -> list[_Finding]:
    command = [tool("ruff"), *what, "--output-format", "json", "--no-cache", "--config", SETTINGS, "."]
    return cast("list[_Finding]", json.loads(run(command, context.tree.root, fine=(0, 1))))


def _rule(code: str) -> str:
    return next((rule for rule, codes in RULES if codes.fullmatch(code)), "PY-1")


def check(context: Context) -> Iterator[Problem]:
    """Run the linter and the formatter over all Python."""
    root = context.tree.root.resolve()
    findings = _ruff(context, "check")
    if not any(finding["code"] == BROKEN for finding in findings):  # The formatter cannot read a broken file.
        findings += _ruff(context, "format", "--check")
    for finding in findings:
        code = finding["code"] or BROKEN
        path = Path(finding["filename"]).resolve().relative_to(root).as_posix()
        text = FORMAT if code == "unformatted" else f"{finding['message'].rstrip('.')} (ruff {code})."
        yield Problem(path, finding["location"]["row"], _rule(code), text)
