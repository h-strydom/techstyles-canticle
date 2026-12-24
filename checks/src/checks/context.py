"""What each check gets to look at."""

from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from checks.commands import git
from checks.history import Change, Commit, read_history, read_pending
from checks.problem import Problem
from checks.tree import Tree


@dataclass(frozen=True)
class ChangeSet:
    """The changes of one commit, or the pending ones, with the versions before and after them."""

    changes: tuple[Change, ...]
    before: str
    commit: Commit | None = None

    def problem(self, path: str, rule: str, message: str) -> Problem:
        """Report a problem at the commit, or at the file when it is not committed yet."""
        if self.commit:
            return Problem(self.commit.name, 0, rule, f"{path}: {message}")
        return Problem(path, 0, rule, message)


@dataclass(frozen=True)
class Context:
    """The files, the commits, and which checks exist."""

    repository: Path
    tree: Tree
    staged: bool = False
    claims: Mapping[str, frozenset[str]] = field(default_factory=dict[str, frozenset[str]])

    @cached_property
    def commits(self) -> tuple[Commit, ...]:
        """All commits. The quick run looks only at what is staged, and gets none."""
        return () if self.staged else read_history(self.repository)

    @cached_property
    def pending(self) -> tuple[Change, ...]:
        """The changes that are not committed yet."""
        return read_pending(self.repository, staged=self.staged)

    def change_sets(self) -> Iterator[ChangeSet]:
        """Give the changes of each commit after the first, and then the pending ones."""
        for commit in self.commits:
            if commit.parents:
                yield ChangeSet(commit.changes, commit.parents[0], commit)
        yield ChangeSet(self.pending, "HEAD")

    def at(self, version: str, path: str) -> str:
        """Return a text file as it was in a commit."""
        return git(self.repository, "show", f"{version}:{path}").replace("\r\n", "\n")


@dataclass(frozen=True)
class Check:
    """One check: its name, the rules that it guards, and whether it runs before each commit."""

    name: str
    rules: frozenset[str]
    run: Callable[[Context], Iterable[Problem]]
    quick: bool = True
