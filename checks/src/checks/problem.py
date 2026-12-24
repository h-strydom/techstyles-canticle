"""What a check reports."""

from dataclasses import dataclass
from typing import override


@dataclass(frozen=True, order=True)
class Problem:
    """One broken rule, in one place, with what to do about it.

    `last` is the last line that the problem covers. An exception may stand anywhere from `line` to `last`.
    A `line` of 0 means that the problem has no line, as with a commit. `exception` is the name that an exception
    must use, from the list in settings.py. A problem without that name has no exception.
    """

    path: str
    line: int
    rule: str
    message: str
    last: int = 0
    exception: str = ""

    def covers(self, line: int) -> bool:
        """Say whether an exception on this line stands next to the problem."""
        return self.line <= line <= max(self.line, self.last)

    @override
    def __str__(self) -> str:
        place = f"{self.path}:{self.line}" if self.line else self.path
        return f"{place}: {self.rule}: {self.message}"
