"""The commits of this branch, and the changes that are not committed yet."""

from dataclasses import dataclass
from pathlib import Path

from checks.commands import git

RECORD, FIELD = "\x1e", "\x1f"
FORMAT = f"--format={RECORD}{FIELD.join(('%H', '%P', '%ae', '%ce', '%B'))}{FIELD}"


@dataclass(frozen=True)
class Change:
    """A file in one commit. The status is A (added), M (changed), D (deleted) or T (another kind of file)."""

    status: str
    path: str


@dataclass(frozen=True)
class Commit:
    """One commit, with its changes against its first parent."""

    hash: str
    parents: tuple[str, ...]
    emails: tuple[str, ...]
    message: str
    changes: tuple[Change, ...]

    @property
    def name(self) -> str:
        """The way that a problem names this commit."""
        return f"commit {self.hash[:10]}"


def read_changes(lines: str) -> tuple[Change, ...]:
    """Read the lines that git prints for --name-status."""
    pairs = (line.split("\t", 1) for line in lines.splitlines() if "\t" in line)
    return tuple(Change(status[0], path) for status, path in pairs)


def has_commits(repository: Path) -> bool:
    """Say whether the branch has a commit at all."""
    return bool(git(repository, "rev-parse", "--verify", "--quiet", "HEAD", fine=(0, 1)).strip())


def read_history(repository: Path) -> tuple[Commit, ...]:
    """Read every commit that HEAD contains, the oldest first."""
    if not has_commits(repository):
        return ()
    log = git(
        repository,
        *("log", "--reverse", "--topo-order", "--no-renames", "--name-status", "--diff-merges=first-parent"),
        FORMAT,
    )
    commits: list[Commit] = []
    for record in log.split(RECORD)[1:]:
        commit, parents, author, committer, message, changes = record.split(FIELD)
        commits.append(
            Commit(commit, tuple(parents.split()), (author, committer), message.strip(), read_changes(changes))
        )
    return tuple(commits)


def read_pending(repository: Path, *, staged: bool) -> tuple[Change, ...]:
    """Read what differs from the last commit: only what is staged, or everything in the working folder."""
    if not has_commits(repository):
        return ()
    what = ["--cached"] if staged else []
    return read_changes(git(repository, "diff", *what, "--no-renames", "--name-status", "HEAD"))
