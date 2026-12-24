"""DEC-2 and DEC-3: the form of a decision record, and that an accepted one stays as it was."""

import re
from collections.abc import Iterator

from checks.context import ChangeSet, Context
from checks.history import Change
from checks.problem import Problem
from checks.settings import MAX_DECISION_WORDS

FOLDER = "standards/decisions/"
NAME = re.compile(rf"{FOLDER}(?P<number>\d{{4}})-[a-z0-9-]+\.md")
STATUS = re.compile(r"^Status: (?P<word>proposed|accepted|superseded by (?P<by>\d{4}))$", re.MULTILINE)
PARTS = (
    ("a line `Date: YYYY-MM-DD`", re.compile(r"^Date: \d{4}-\d\d-\d\d$", re.MULTILINE)),
    ("the part `## Context`", re.compile(r"^## Context$", re.MULTILINE)),
    ("the part `## Decision`", re.compile(r"^## Decision$", re.MULTILINE)),
    ("the part `## Consequences`", re.compile(r"^## Consequences$", re.MULTILINE)),
)


def _check_form(path: str, number: str, text: str, numbers: list[str]) -> Iterator[str]:
    if not text.startswith(f"# {number}: "):
        yield f"The first line must be `# {number}: ` and the title."
    if numbers.count(number) > 1:
        yield f"The number {number} is used twice. Take the next free one."
    status = STATUS.search(text)
    if status is None:
        yield "Add `Status: proposed`, `Status: accepted` or `Status: superseded by NNNN`."
    elif status["by"] and (status["by"] not in numbers or status["by"] == number):
        yield f"There is no other record {status['by']}."
    missing = [name for name, form in PARTS if not form.search(text)]
    if missing:
        yield f"Add {' and '.join(missing)}."
    words = len(text.split())
    if words > MAX_DECISION_WORDS:
        yield f"{path.removeprefix(FOLDER)} has {words} words. Two pages are about {MAX_DECISION_WORDS}."


def _without_status(text: str) -> str:
    return STATUS.sub("Status:", text, count=1).strip()


def _text_after(context: Context, work: ChangeSet, path: str) -> str:
    if work.commit:
        gone = Change("D", path) in work.changes
        return "" if gone else context.at(work.commit.hash, path)
    return (context.tree.text(path) or "") if context.tree.has(path) else ""


def _check_history(context: Context) -> Iterator[Problem]:
    for work in context.change_sets():
        for change in work.changes:
            if not NAME.fullmatch(change.path) or change.status == "A":
                continue
            old = context.at(work.before, change.path)
            status = STATUS.search(old)
            if status is None or status["word"] == "proposed":
                continue
            new = _text_after(context, work, change.path)
            still = STATUS.search(new)
            if _without_status(old) != _without_status(new) or still is None or still["word"] == "proposed":
                text = "An accepted record is never rewritten or removed. Write a new one that supersedes it."
                yield work.problem(change.path, "DEC-3", text)


def check(context: Context) -> Iterator[Problem]:
    """Check the form of each record, and what happened to the accepted ones."""
    paths = [path for path in context.tree.files if path.startswith(FOLDER)]
    numbers = [match["number"] for match in map(NAME.fullmatch, paths) if match]
    for path in paths:
        match = NAME.fullmatch(path)
        if match is None:
            yield Problem(path, 1, "DEC-2", "Name a record NNNN-title.md, with small letters and hyphens.")
            continue
        for wrong in _check_form(path, match["number"], context.tree.text(path) or "", numbers):
            yield Problem(path, 1, "DEC-2", wrong)
    yield from _check_history(context)
