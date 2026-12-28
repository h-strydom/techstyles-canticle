"""UI-7: one format for TypeScript and CSS, and the common errors in CSS. The program Biome does both."""

from collections.abc import Iterator
from typing import NotRequired, TypedDict, cast

from checks import node
from checks.commands import run_for_report
from checks.context import Context
from checks.problem import Problem
from checks.source import SCRIPTS, STYLES

FORMAT = "The format is not ours. Run: uv run check --format"


class _Position(TypedDict):
    line: int


class _Location(TypedDict):
    path: str
    start: NotRequired[_Position]


class _Finding(TypedDict):
    severity: str
    message: str
    category: str
    location: NotRequired[_Location]


class _Report(TypedDict):
    diagnostics: list[_Finding]


def check(context: Context) -> Iterator[Problem]:
    """Report each file that is not formatted, and each error in a style sheet."""
    if not any(True for _ in context.tree.ours(*SCRIPTS, *STYLES)):
        return
    command = node.command(context.repository, "@biomejs/biome/bin/biome", "ci", "--colors=off", "--reporter=json", ".")
    report = cast("_Report", run_for_report(command, context.tree.root))
    for finding in report["diagnostics"]:
        if finding["severity"] == "information" or "location" not in finding:
            continue
        location = finding["location"]
        line = location.get("start", {"line": 1})["line"] or 1
        category = finding["category"]
        text = FORMAT if category == "format" else f"{finding['message'].rstrip('.')} (biome {category})."
        yield Problem(location["path"].replace("\\", "/"), line, "UI-7", text)
