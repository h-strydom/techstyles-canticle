"""WRI-4: AGENTS.md is short, and the commands in it exist."""

import shlex
from collections.abc import Callable, Iterator

from checks.context import Context
from checks.markdown import code
from checks.problem import Problem
from checks.settings import MAX_AGENTS_FILE_LINES

FILE = "AGENTS.md"
START = ["uv", "run", "check"]


def _exists(command: list[str], options: frozenset[str]) -> bool:
    if command[: len(START)] != START:
        return False
    return all(word in options for word in command[len(START) :] if word.startswith("-"))


def make_check(options: frozenset[str]) -> Callable[[Context], Iterator[Problem]]:
    """Make the check for the options that our command has."""

    def check(context: Context) -> Iterator[Problem]:
        text = context.tree.text(FILE) if context.tree.has(FILE) else None
        if text is None:
            yield Problem(FILE, 0, "WRI-4", "The file is missing. Agents read it first.")
            return
        size = len(text.splitlines())
        if size > MAX_AGENTS_FILE_LINES:
            yield Problem(
                FILE, size, "WRI-4", f"The file has {size} lines, and must stay under 200. Link to the rules."
            )
        for line, piece in code(text):
            if piece.startswith("uv ") and not _exists(shlex.split(piece), options):
                yield Problem(FILE, line, "WRI-4", f"The command `{piece}` does not exist. Correct it or take it out.")

    return check
