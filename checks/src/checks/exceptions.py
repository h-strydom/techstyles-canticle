"""CHK-4: an exception stands next to what it covers, names one rule and gives a reason."""

import re
import tomllib
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import cast

from checks.comments import comments
from checks.context import Context
from checks.problem import Problem
from checks.settings import MAY_BE_EXCEPTED, NEVER_DISABLED
from checks.source import SCRIPTS, STYLES
from checks.tree import Tree

RULE = "CHK-4"
OURS = re.compile(r"check:\s*allow\b\s*(?P<rule>[A-Z]+-\d+(?:/\w+)?)?(?P<reason>.*)")
RUFF = re.compile(r"#\s*noqa(?::\s*(?P<codes>[A-Z]+\d+(?:[,\s]+[A-Z]+\d+)*))?(?P<reason>.*)", re.IGNORECASE)
PYRIGHT = re.compile(r"#\s*pyright:\s*ignore(?:\[(?P<codes>[^\]]*)\])?(?P<reason>.*)")
# A comment that starts with the name of a tool switches that tool. Only the two forms above are allowed.
SWITCH = re.compile(
    r"(?:#|--|;|//|/\*|<!--)\s*(?:(?:ruff|flake8|isort|type|mypy|pylint|pyre|fmt|yapf|black|autopep8|jscpd)\s*:"
    + r"|(?:based)?pyright\s*:(?!\s*ignore)|pragma\b)",
    re.IGNORECASE,
)
PACKAGE_TOOLS = {"uv"}

# Words by which a comment switches a tool for TypeScript or CSS. They are looked for on every line, also inside
# strings: a mistake then refuses too much, never too little.
SCRIPT_SWITCH = re.compile(
    r"oxlint-(?:disable|enable)|eslint-(?:disable|enable|env)|(?://|/\*)\s*eslint\b|@ts-[a-z]|biome-ignore"
    + r"|prettier-ignore|(?:v8|c8|istanbul|node:coverage)\s+(?:ignore|disable)|@(?:public|beta|alias)\b",
    re.IGNORECASE,  # tsc reads its words in any case.
)
OXLINT = re.compile(r"^\s*(?://|\{?/\*)\s*oxlint-disable-next-line\s+(?P<rule>[\w./-]+)\s+--\s+(?P<reason>.*)$")
EXPECTED = re.compile(r"^\s*(?://|\{?/\*)\s*@ts-expect-error\s+TS\d+:(?P<reason>.*)$")


@dataclass(frozen=True)
class Allowed:
    """One exception in the form of this repository."""

    path: str
    line: int
    rule: str


def _has_reason(text: str) -> bool:
    return bool(re.search(r"\w+\W+\w+", text))


def _tool_exception(comment: str) -> str | None:
    """Return what is wrong with an exception for ruff or basedpyright."""
    if SWITCH.search(comment):
        return "This switches a tool. Only `# noqa: C901 reason` and `# pyright: ignore[rule] reason` may do that."
    for form in (RUFF, PYRIGHT):
        match = form.search(comment)
        if match is None:
            continue
        codes = re.split(r"[,\s]+", (match["codes"] or "").strip())
        if len(codes) != 1 or not codes[0]:
            return "An exception names exactly one rule."
        if not _has_reason(match["reason"]):
            return "Write the reason behind this exception, on the same line."
    return None


def _script_exception(line: str) -> str | None:
    """Return what is wrong with a line that switches a tool for TypeScript or CSS."""
    switches = SCRIPT_SWITCH.findall(line)
    if not switches:
        return None
    match = OXLINT.match(line) or EXPECTED.match(line)
    if match is None or len(switches) != 1:
        return (
            "This switches a tool. Only `// oxlint-disable-next-line rule -- reason` and"
            " `// @ts-expect-error TS1234: reason` may do that."
        )
    if match.re is OXLINT and match["rule"].rpartition("/")[2] in NEVER_DISABLED:
        return f"The rule {match['rule']} has no exception. Repair the problem."
    if not _has_reason(match["reason"]):
        return "Write the reason behind this exception, on the same line."
    return None


def _tool_exceptions(path: str, text: str) -> Iterator[tuple[int, str]]:
    if path.endswith(SCRIPTS + STYLES):
        found = ((number, _script_exception(line)) for number, line in enumerate(text.splitlines(), start=1))
    else:
        found = ((number, _tool_exception(comment)) for number, comment in comments(path, text).items())
    for number, wrong in found:
        if wrong:
            yield number, wrong


def _own_exceptions(tree: Tree) -> Iterator[tuple[Allowed, bool]]:
    for path, text in tree.ours():
        for line, comment in comments(path, text).items():
            match = OURS.search(comment)
            if match:
                yield Allowed(path, line, match["rule"] or ""), _has_reason(match["reason"])


def is_excepted(line: str, name: str) -> bool:
    """Say whether a line carries a good exception with this name. This is for lines of old commits."""
    match = OURS.search(line)
    return bool(match) and name in MAY_BE_EXCEPTED and match["rule"] == name and _has_reason(match["reason"])


def _package_settings(context: Context) -> Iterator[Problem]:
    for path, text in context.tree.ours("/pyproject.toml"):
        try:
            tools = cast("dict[str, dict[str, object]]", tomllib.loads(text)).get("tool", {})
        except tomllib.TOMLDecodeError as error:
            yield Problem(path, 1, RULE, f"This file cannot be read: {error}.")
            continue
        for name in sorted(tools.keys() - PACKAGE_TOOLS):
            wrong = f"[tool.{name}] would change a check for one package. All settings are in the root pyproject.toml."
            yield Problem(path, 1, RULE, wrong)


def check(context: Context) -> Iterator[Problem]:
    """Refuse exceptions that are not in a good form, and settings beside the ones at the root."""
    for allowed, has_reason in _own_exceptions(context.tree):
        if not allowed.rule or not has_reason:
            text = "Write an exception as `check: allow SIZ-1: the reason`, with one rule and why."
            yield Problem(allowed.path, allowed.line, RULE, text)
        elif allowed.rule not in MAY_BE_EXCEPTED:
            text = f"Only these have an exception: {', '.join(sorted(MAY_BE_EXCEPTED))}. Repair the problem."
            yield Problem(allowed.path, allowed.line, RULE, text)
    for path, text in context.tree.ours():
        for line, wrong in _tool_exceptions(path, text):
            yield Problem(path, line, RULE, wrong)
    yield from _package_settings(context)


def apply(problems: Iterable[Problem], tree: Tree, *, report_unused: bool) -> list[Problem]:
    """Take away the problems that an exception covers, and report exceptions that cover nothing."""
    allowed = {item for item, has_reason in _own_exceptions(tree) if item.rule in MAY_BE_EXCEPTED and has_reason}
    used: set[Allowed] = set()
    left: list[Problem] = []
    for problem in problems:
        covering = {
            item
            for item in allowed
            if (item.path, item.rule) == (problem.path, problem.exception) and problem.covers(item.line)
        }
        used |= covering
        if not covering:
            left.append(problem)
    if report_unused:
        left += [
            Problem(item.path, item.line, RULE, f"Nothing here breaks {item.rule} any more. Remove the exception.")
            for item in allowed - used
        ]
    return left
