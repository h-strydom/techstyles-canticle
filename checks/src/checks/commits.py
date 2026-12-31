"""COM-1, COM-2 and TST-1: what a commit says, and that a fix has a test."""

import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from checks.commands import ToolFailedError, git
from checks.context import Context
from checks.history import Change, read_changes
from checks.problem import Problem
from checks.settings import COMMIT_TYPES
from checks.size import is_test

FIRST_LINE = re.compile(rf"(?P<type>{'|'.join(COMMIT_TYPES)})\([\w./-]+\): \S.*")
# GitHub writes this one itself, and here the number is right.
GITHUB_MERGE = re.compile(r"Merge pull request #\d+ from \S+")
TICKET = re.compile(r"^Ticket: \d+$", re.MULTILINE)
TRAILER = re.compile(r"^(Ticket|[A-Z][a-z]+(-[A-Z]?[a-z]+)+): ")


def check_message(message: str, place: str, *, merge: bool) -> Iterator[Problem]:
    """Check the text of one commit."""
    first, *rest = message.strip().splitlines() or [""]
    if merge and GITHUB_MERGE.fullmatch(first):
        message = "\n".join(rest)
    if re.search(r"#\d", message):
        yield Problem(
            place,
            0,
            "COM-2",
            "GitHub turns # and a number into a link to an unrelated issue. Leave out the #.",
        )
    if merge:
        return
    if not FIRST_LINE.fullmatch(first):
        types = ", ".join(COMMIT_TYPES)
        text = f"The first line must look like `fix(tools/scenarios): keep the order`. The types are {types}."
        yield Problem(place, 0, "COM-1", text)
    if rest and rest[0].strip():
        yield Problem(place, 0, "COM-1", "Leave the second line empty.")
    if not any(line.strip() and not TRAILER.match(line) for line in rest):
        yield Problem(place, 0, "COM-2", "Say in the body why the change is needed.")
    if not TICKET.search(message):
        yield Problem(place, 0, "COM-2", "Name the ticket on a line of its own, such as `Ticket: 4061`.")


def check_fix(message: str, changes: Iterable[Change], place: str) -> Iterator[Problem]:
    """Check that a fix adds or changes a test."""
    match = FIRST_LINE.match(message)
    if match and match["type"] == "fix" and not any(is_test(c.path) and c.status != "D" for c in changes):
        text = "A fix adds or changes a test that failed before it. A correction of text only is `docs`."
        yield Problem(place, 0, "TST-1", text)


def changes_of(repository: Path, commit: str) -> tuple[Change, ...]:
    """Return what one commit changed. Without the parent to compare with, git prints a merge in another form."""
    form = ("--no-renames", "--raw", "--no-abbrev", "--diff-merges=first-parent", "--format=")
    return read_changes(git(repository, "show", *form, commit))


def check(context: Context) -> Iterator[Problem]:
    """Check every commit of this branch."""
    if git(context.repository, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise ToolFailedError("This copy has only a part of the commits. Run: git fetch --unshallow")
    for commit in () if context.staged else context.commits:
        merge = len(commit.parents) > 1
        yield from check_message(commit.message, commit.name, merge=merge)
        if not merge:
            yield from check_fix(commit.message, commit.changes, commit.name)
