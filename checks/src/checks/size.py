"""SIZ-1 and SIZ-4: how long a file may be."""

from collections.abc import Iterator
from fnmatch import fnmatchcase
from pathlib import PurePosixPath

from checks.comments import comments
from checks.context import Context
from checks.problem import Problem
from checks.settings import MAX_LINES, MAX_TEST_LINES, NO_SIZE_LIMIT

EXCEPTION_NEAR_THE_TOP = 10


def is_test(path: str) -> bool:
    """Say whether a file belongs to the tests."""
    file = PurePosixPath(path)
    return "tests" in file.parts[:-1] or file.name.startswith("test_") or file.stem.endswith("_test")


def _counted_lines(path: str, text: str) -> int:
    said = comments(path, text)
    lines = enumerate(text.splitlines(), start=1)
    return sum(1 for number, line in lines if line.strip() and line.strip() != said.get(number, "").strip())


def check(context: Context) -> Iterator[Problem]:
    """Report files above the limit."""
    for path, text in context.tree.ours():
        if any(fnmatchcase(path, pattern) for pattern in NO_SIZE_LIMIT):
            continue
        limit = MAX_TEST_LINES if is_test(path) else MAX_LINES
        size = _counted_lines(path, text)
        if size > limit:
            message = f"This file has {size} lines and the limit is {limit}. Split it by subject."
            yield Problem(path, 1, "SIZ-1", message, last=EXCEPTION_NEAR_THE_TOP, exception="SIZ-1")
