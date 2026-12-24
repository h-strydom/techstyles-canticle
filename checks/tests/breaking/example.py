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
    also: tuple[str, ...]
    break_it: Break

    @property
    def name(self) -> str:
        """The name that pytest shows."""
        return f"{self.rule}-{self.check}-{self.break_it.__name__}"


EXAMPLES: list[Example] = []


def refused(rule: str, check: str, says: str, also: tuple[str, ...] = ()) -> Callable[[Break], Break]:
    """Add a function to the list. It gets the clean repository and breaks one rule in it.

    `also` names other rules that the same check refuses in the same way, so that they need no example.
    """

    def add(break_it: Break) -> Break:
        EXAMPLES.append(Example(rule, check, says, also, break_it))
        return break_it

    return add
