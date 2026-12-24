"""CHK-4: an exception stands next to what it covers, names one rule and gives a reason."""

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from checks.comments import comments
from checks.context import Context
from checks.problem import Problem
from checks.tree import Tree

RULE = "CHK-4"
OURS = re.compile(r"check:\s*allow\b\s*(?P<rule>[A-Z]+-\d+)?(?P<reason>.*)")
RUFF = re.compile(r"#\s*noqa(?::\s*(?P<codes>[A-Z]+\d+(?:[,\s]+[A-Z]+\d+)*))?(?P<reason>.*)", re.IGNORECASE)
PYRIGHT = re.compile(r"#\s*pyright:\s*ignore(?:\[(?P<codes>[^\]]*)\])?(?P<reason>.*)")
WHOLE_FILE = re.compile(
    r"#\s*(ruff:\s*(noqa|disable|ignore|file-ignore)|flake8:\s*noqa|pyright:(?!\s*ignore)|type:\s*ignore|fmt:|pragma:)"
)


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
    if WHOLE_FILE.search(comment):
        return "This turns a check off without naming one rule on one line. Name the rule on the line itself."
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


def _own_exceptions(tree: Tree) -> Iterator[tuple[Allowed, bool]]:
    for path, text in tree.ours():
        for line, comment in comments(path, text).items():
            match = OURS.search(comment)
            if match:
                yield Allowed(path, line, match["rule"] or ""), _has_reason(match["reason"])


def check(context: Context) -> Iterator[Problem]:
    """Refuse exceptions without a rule or a reason."""
    for allowed, has_reason in _own_exceptions(context.tree):
        if not allowed.rule or not has_reason:
            text = "Write an exception as `check: allow SIZ-1: the reason`, with one rule and why."
            yield Problem(allowed.path, allowed.line, RULE, text)
    for path, text in context.tree.ours(".py"):
        for line, comment in comments(path, text).items():
            wrong = _tool_exception(comment)
            if wrong:
                yield Problem(path, line, RULE, wrong)


def apply(problems: Iterable[Problem], tree: Tree, *, report_unused: bool) -> list[Problem]:
    """Take away the problems that an exception covers, and report exceptions that cover nothing."""
    allowed = {item for item, has_reason in _own_exceptions(tree) if item.rule and has_reason}
    used: set[Allowed] = set()
    left: list[Problem] = []
    for problem in problems:
        covering = {
            item
            for item in allowed
            if (item.path, item.rule) == (problem.path, problem.rule) and problem.covers(item.line)
        }
        used |= covering
        if not covering or problem.rule == RULE:
            left.append(problem)
    if report_unused:
        left += [
            Problem(item.path, item.line, RULE, f"Nothing here breaks {item.rule} any more. Remove the exception.")
            for item in allowed - used
        ]
    return left
