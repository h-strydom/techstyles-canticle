"""Gives what is Unreleased in the changelog the number of the version that the owner will take.

That number counts the commits of the handover itself: this one and the merge into main. So it is the last commit on
a branch that holds all of main.
"""

from datetime import date
from pathlib import Path

from ror_missions.changelog import CHANGELOG, UNRELEASED, sections
from ror_missions.news import ROOT, said_by_git, version

FIRST_CHECKED = 1024  # The sections up to here were written afterwards, so no commit brought them one by one.
HEADING = f"## {UNRELEASED}\n"


class ReleaseError(Exception):
    """The number would be wrong, or there is nothing to give one."""


def _count(root: Path, commit: str = "HEAD") -> int:
    return int(version(root, commit) or 0)


def _refusal(root: Path) -> str | None:
    if (said_by_git(root, "branch", "--show-current") or "").strip() == "main":
        return "Release on the branch that you will merge into main, not on main."
    if (said_by_git(root, "status", "--porcelain", "--untracked-files=no") or "").strip():
        return "Commit everything first."
    for main in ("main", "exchange/main"):
        known = said_by_git(root, "rev-parse", "--verify", "--quiet", main) is not None
        if known and said_by_git(root, "merge-base", "--is-ancestor", main, "HEAD") is None:
            return f"Merge {main} into your branch first."
    return None


def release(root: Path = ROOT, today: date | None = None) -> int:
    """Put the number and the date over the Unreleased lines, and return the number."""
    if why := _refusal(root):
        raise ReleaseError(why)
    file = root / CHANGELOG
    text = file.read_text(encoding="utf-8")
    if not any(each.number is None and each.kinds for each in sections(text)):
        raise ReleaseError("There is nothing under Unreleased.")
    number = _count(root) + 2
    heading = f"{HEADING}\n## {number} - {today or date.today()}\n"  # The day where the owner lives.
    _ = file.write_text(text.replace(HEADING, heading, 1), encoding="utf-8", newline="\n")
    return number


def misnumbered(root: Path = ROOT) -> str | None:
    """Say what is wrong with the newest number in the changelog: the owner could never take that version."""
    text = (root / CHANGELOG).read_text(encoding="utf-8")
    number = max((each.number for each in sections(text) if each.number), default=0)
    if number <= FIRST_CHECKED:
        return None
    wrong = f"No version {number} of main brings its section. Undo that heading and run `ror-missions release` again."
    added = (said_by_git(root, "log", "--format=%H", "--reverse", f"-S## {number} - ", "--", CHANGELOG) or "").split()
    if not added:  # Written, and not committed yet.
        return None if _count(root) + 2 == number else wrong
    head = (said_by_git(root, "rev-parse", "HEAD") or "").strip()
    if added[0] == head and _count(root) + 1 == number:
        return None
    merges = said_by_git(root, "rev-list", "--merges", "--ancestry-path", f"{added[0]}..HEAD") or ""
    return None if any(_count(root, merge) == number for merge in merges.split()) else wrong
