"""WRI-4: AGENTS.md is short."""

from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import MAX_AGENTS_FILE_LINES

FILE = "AGENTS.md"


def check(context: Context) -> Iterator[Problem]:
    """Check that the file exists and stays under the limit."""
    size = len((context.tree.text(FILE) or "").splitlines()) if context.tree.has(FILE) else 0
    if size == 0:
        yield Problem(FILE, 0, "WRI-4", "The file is missing or empty. Agents read it first.")
    if size > MAX_AGENTS_FILE_LINES:
        yield Problem(FILE, size, "WRI-4", f"The file has {size} lines, and must stay under 200. Link to the rules.")
