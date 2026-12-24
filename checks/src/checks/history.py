"""The commits of this branch, and the changes that are not committed yet."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from checks.commands import git, git_bytes

RECORD, FIELD = "\x1e", "\x1f"
FORMAT = f"--format={RECORD}{FIELD.join(('%H', '%P', '%cs', '%ae', '%ce', '%B'))}{FIELD}"


@dataclass(frozen=True)
class Change:
    """A file in one commit. The status is A (added), M (changed), D (deleted) or T (another kind of file).

    `blob` is the name that git gives to the new content. It is empty when git has not stored that content yet.
    """

    status: str
    path: str
    blob: str = ""


@dataclass(frozen=True)
class Commit:
    """One commit, with its changes against its first parent."""

    hash: str
    parents: tuple[str, ...]
    date: str
    emails: tuple[str, ...]
    message: str
    changes: tuple[Change, ...]

    @property
    def name(self) -> str:
        """The way that a problem names this commit."""
        return f"commit {self.hash[:10]}"


def read_changes(lines: str) -> tuple[Change, ...]:
    """Read the lines that git prints for --raw."""
    found: list[Change] = []
    for line in lines.splitlines():
        if line.startswith(":"):
            details, path = line.split("\t", 1)
            _, _, _, blob, status = details.split()
            found.append(Change(status[0], path, blob if blob.strip("0") else ""))
    return tuple(found)


def has_commits(repository: Path) -> bool:
    """Say whether the branch has a commit at all."""
    return bool(git(repository, "rev-parse", "--verify", "--quiet", "HEAD", fine=(0, 1)).strip())


def read_history(repository: Path) -> tuple[Commit, ...]:
    """Read every commit that HEAD contains, the oldest first."""
    if not has_commits(repository):
        return ()
    log = git(
        repository,
        *("log", "--reverse", "--topo-order", "--no-renames", "--raw", "--no-abbrev", "--diff-merges=first-parent"),
        FORMAT,
    )
    commits: list[Commit] = []
    for record in log.split(RECORD)[1:]:
        commit, parents, date, author, committer, message, changes = record.split(FIELD)
        commits.append(
            Commit(commit, tuple(parents.split()), date, (author, committer), message.strip(), read_changes(changes))
        )
    return tuple(commits)


def read_pending(repository: Path, *, staged: bool) -> tuple[Change, ...]:
    """Read what differs from the last commit: only what is staged, or everything in the working folder."""
    if not has_commits(repository):
        return ()
    what = ["--cached"] if staged else []
    return read_changes(git(repository, "diff", *what, "--no-renames", "--raw", "--no-abbrev", "HEAD"))


def read_edits(repository: Path, folder: str) -> tuple[tuple[str, str, str, str], ...]:
    """Read which files of a folder were changed or removed: commit, path, and the names of both contents.

    A merge is compared with each of its parents, so that it cannot drop or change what only one of them has.
    """
    if not has_commits(repository):
        return ()
    options = ("--reverse", "--topo-order", "--no-renames", "--raw", "--no-abbrev", "--diff-merges=separate")
    log = git(repository, "log", *options, "--diff-filter=MDT", f"--format={RECORD}%H")
    found: dict[tuple[str, str, str, str], None] = {}
    for record in log.split(RECORD)[1:]:
        commit, _, changes = record.partition("\n")
        for line in changes.splitlines():
            details, _, path = line.partition("\t")
            if path.startswith(folder):
                _, _, old, new, _ = details.split()
                found[commit, path, old, new] = None
    return tuple(found)


def read_blobs(repository: Path, blobs: Iterable[str]) -> dict[str, bytes]:
    """Read the contents that git stored under these names."""
    wanted = list(dict.fromkeys(blobs))
    data = git_bytes(repository, "cat-file", "--batch", given="".join(f"{blob}\n" for blob in wanted))
    found: dict[str, bytes] = {}
    start = 0
    for blob in wanted:
        end = data.index(b"\n", start)
        words = data[start:end].split()
        start = end + 1
        if words[1] == b"blob":  # A submodule has a name that git does not know.
            size = int(words[2])
            found[blob] = data[start : start + size]
            start += size + 1
    return found
