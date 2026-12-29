"""The linter for TypeScript, oxlint, with the settings in .oxlintrc.json.

The quick run leaves out the rules that need types: they need the installed types of React, and the copy of the
staged files has none. The full run has them all.
"""

import re
from collections.abc import Iterator
from typing import NotRequired, TypedDict, cast

from checks import node, ts_switches
from checks.commands import run_for_report
from checks.context import Context
from checks.problem import Problem
from checks.source import SCRIPTS

SETTINGS = ".oxlintrc.json"
RULES = (
    ("SIZ-2", re.compile(r"max-lines-per-function")),
    ("SIZ-3", re.compile(r"complexity")),
    ("UI-1", re.compile(r"forbid-elements|no-danger|no-static-element-interactions|click-events-have-key-events")),
    ("UI-3", re.compile(r"forbid-dom-props")),
    ("UI-4", re.compile(r"set-state-in-.*|no-deriving-state-in-effects|rules-of-hooks|exhaustive-deps")),
    ("UI-6", re.compile(r"no-restricted-(globals|properties|imports)")),
    ("UI-5", re.compile(r"no-explicit-any|no-unsafe-.*|no-non-null-assertion|switch-exhaustiveness-check")),
    ("LAY-9", re.compile(r"no-cycle")),
    ("TST-6", re.compile(r"no-disabled-tests|no-focused-tests|expect-expect")),
    ("CHK-4", re.compile(r"ban-ts-comment")),
)


class _Span(TypedDict):
    line: int


class _Label(TypedDict):
    span: _Span


class _Finding(TypedDict):
    message: str
    filename: str
    labels: list[_Label]
    code: NotRequired[str]
    help: NotRequired[str]


class _Report(TypedDict):
    diagnostics: list[_Finding]
    number_of_files: int


def _rule(code: str, message: str, advice: str) -> str:
    if "disable directive" in message:
        return "CHK-4"
    if "tools/interface" in advice:  # Our own words for a raw control, on restrictions that the door shares.
        return "UI-1"
    name = code.partition("(")[2].rstrip(")")
    return next((rule for rule, names in RULES if names.fullmatch(name)), "UI-7")


def check(context: Context) -> Iterator[Problem]:
    """Report errors and warnings alike."""
    if not any(True for _ in context.tree.ours(*SCRIPTS)):
        return
    yield from ts_switches.check(context)
    types = () if context.staged else ("--type-aware",)
    command = node.command(
        context.repository,
        "oxlint/bin/oxlint",
        *types,
        *("--config", SETTINGS, "--disable-nested-config", "--report-unused-disable-directives"),
        *("--deny-warnings", "--format", "json", "."),
    )
    report = cast("_Report", run_for_report(command, context.tree.root))
    for finding in report["diagnostics"]:
        code = finding.get("code", "")
        line = finding["labels"][0]["span"]["line"] if finding["labels"] else 1
        message = " ".join(finding["message"].split()).rstrip(".")
        advice = finding.get("help", "")
        said = f"{message}. {advice.rstrip('.')}" if "tools/interface" in advice else message
        text = f"{said} (oxlint {code})." if code else f"{said} (oxlint)."
        yield Problem(finding["filename"].replace("\\", "/"), line, _rule(code, message, advice), text)
