"""UI-5: all TypeScript has strict types. The compiler checks them, with the settings in tsconfig.json."""

import re
from collections.abc import Iterator

from checks import node
from checks.commands import ToolFailedError, attempt
from checks.context import Context
from checks.problem import Problem
from checks.source import SCRIPTS

FINDING = re.compile(r"^(?P<path>[^\s(][^(\n]*)\((?P<line>\d+),\d+\): error (?P<code>TS\d+): (?P<message>.*)$", re.M)
UNUSED_EXPECTATION = "TS2578"


def check(context: Context) -> Iterator[Problem]:
    """Report each type error."""
    if not any(True for _ in context.tree.ours(*SCRIPTS)):
        return
    command = node.command(
        context.repository, "typescript/bin/tsc", "--project", "tsconfig.json", "--noEmit", "--pretty", "false"
    )
    code, printed, errors = attempt(command, context.tree.root)
    findings = list(FINDING.finditer(printed.replace("\r\n", "\n")))
    if code and not findings:
        raise ToolFailedError(f"tsc stopped with code {code}:\n{printed}{errors}")
    for match in findings:
        rule = "CHK-4" if match["code"] == UNUSED_EXPECTATION else "UI-5"
        text = f"{match['message'].rstrip('.')} (tsc {match['code']})."
        yield Problem(match["path"].replace("\\", "/"), int(match["line"]), rule, text)
