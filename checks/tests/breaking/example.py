"""How an example is written, and the list of all of them."""

from collections.abc import Callable
from dataclasses import dataclass

from repo import Repo

type Break = Callable[[Repo], None]


@dataclass(frozen=True)
class Example:
    """One way to break a rule, the check that refuses it, and words that its message must have."""

    rule: str
    check: str
    says: str
    reports: str
    break_it: Break

    @property
    def name(self) -> str:
        """The name that pytest shows."""
        return f"{self.rule}-{self.check}-{self.break_it.__name__}"


EXAMPLES: list[Example] = []


def refused(rule: str, check: str, says: str, reports: str = "") -> Callable[[Break], Break]:
    """Add a function to the list. It gets the clean repository and breaks one rule in it.

    The message names `reports` when the rule is guarded through another one.
    """

    def add(break_it: Break) -> Break:
        EXAMPLES.append(Example(rule, check, says, reports or rule, break_it))
        return break_it

    return add
