"""What each check gets to look at."""

from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from checks.commands import git
from checks.history import Change, Commit, read_blobs, read_edits, read_history, read_pending
from checks.problem import Problem
from checks.tree import Tree, decode


@dataclass(frozen=True)
class ChangeSet:
    """The changes of one commit, or the pending ones."""

    changes: tuple[Change, ...]
    commit: Commit | None = None

    def problem(self, path: str, rule: str, message: str) -> Problem:
        """Report a problem at the commit, or at the file when it is not committed yet."""
        if self.commit:
            return Problem(self.commit.name, 0, rule, f"{path}: {message}")
        return Problem(path, 0, rule, message)


@dataclass(frozen=True)
class Edit:
    """A text file before and after one commit, or before and after the pending work. `new` is empty when it is gone."""

    path: str
    old: str
    new: str
    commit: str = ""

    def problem(self, rule: str, message: str) -> Problem:
        """Report a problem at the commit, or at the file when it is not committed yet."""
        if self.commit:
            return Problem(f"commit {self.commit[:10]}", 0, rule, f"{self.path}: {message}")
        return Problem(self.path, 0, rule, message)


@dataclass(frozen=True)
class Context:
    """The files, the commits, and which checks exist."""

    repository: Path
    tree: Tree
    staged: bool = False
    claims: Mapping[str, frozenset[str]] = field(default_factory=dict[str, frozenset[str]])

    @cached_property
    def commits(self) -> tuple[Commit, ...]:
        """All commits, the oldest first."""
        return read_history(self.repository)

    @cached_property
    def versions(self) -> tuple[tuple[Commit, str, bytes], ...]:
        """Every content that a file ever had, with the commit that brought it. A push publishes all of them."""
        changes = [(commit, change) for commit in self.commits for change in commit.changes if change.blob]
        first = {(change.path, change.blob): commit for commit, change in reversed(changes)}
        contents = read_blobs(self.repository, (blob for _, blob in first))
        ordered = reversed(first.items())
        return tuple((commit, path, contents[blob]) for (path, blob), commit in ordered if blob in contents)

    @cached_property
    def pending(self) -> tuple[Change, ...]:
        """The changes that are not committed yet."""
        return read_pending(self.repository, staged=self.staged)

    def edits(self, folder: str) -> Iterator[Edit]:
        """Give each change and removal of a file in a folder. The quick run gets only what is staged."""
        committed = () if self.staged else read_edits(self.repository, folder)
        contents = read_blobs(self.repository, (blob for _, _, *both in committed for blob in both if blob.strip("0")))
        for commit, path, *both in committed:
            old, new = ((decode(contents.get(blob, b"")) or "") for blob in both)
            yield Edit(path, old, new, commit)
        work = ChangeSet(self.pending)
        for change in work.changes:
            if change.path.startswith(folder) and change.status != "A":
                yield Edit(change.path, self.at("HEAD", change.path), self.after(work, change.path))

    def at(self, version: str, path: str) -> str:
        """Return a text file as it was in a commit, or nothing if it was not there."""
        return git(self.repository, "show", f"{version}:{path}", fine=(0, 128)).replace("\r\n", "\n")

    def after(self, work: ChangeSet, path: str) -> str:
        """Return a text file as some work left it, or nothing if it is gone."""
        if work.commit:
            return self.at(work.commit.hash, path)
        return (self.tree.text(path) or "") if self.tree.has(path) else ""


@dataclass(frozen=True)
class Check:
    """One check: its name, the rules that it guards, and whether it runs before each commit."""

    name: str
    rules: frozenset[str]
    run: Callable[[Context], Iterable[Problem]]
    quick: bool = True
