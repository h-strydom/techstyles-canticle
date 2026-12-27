"""Tells the owner after `git take` what a player notices, from the changelog, since the take before."""

import subprocess
from collections.abc import Iterator
from pathlib import Path

TAKEN = "refs/canticle/taken"  # Where the last take ended. Only this copy has it.
CHANGELOG = "projects/ror-missions/CHANGELOG.md"
ROOT = Path(__file__).parents[4]


def _git(root: Path, *words: str) -> str | None:
    """Return what git says, or nothing when it refuses."""
    done = subprocess.run(["git", *words], cwd=root, capture_output=True, check=False, encoding="utf-8")
    return done.stdout if done.returncode == 0 else None


def _lines(text: str) -> Iterator[tuple[str, str]]:
    """Give each line of the changelog with the heading over it."""
    part = ""
    for line in text.splitlines():
        if line.startswith("### "):
            part = line.removeprefix("### ")
        elif line.startswith("- "):
            yield part, line


def new_lines(before: str, now: str) -> list[str]:
    """Return the lines that were not there before, each part under its heading."""
    known = {line for _, line in _lines(before)}
    parts: dict[str, list[str]] = {}
    for part, line in _lines(now):
        if line not in known:
            parts.setdefault(part, []).append(line)
    return [said for part, lines in parts.items() for said in ("", part, *lines)]


def news(root: Path = ROOT) -> list[str]:
    """Return what is new since the last take, and remember that it was told.

    The first time nobody remembered anything. Then it is what the merge of this take brought.
    """
    head = _git(root, "rev-parse", "HEAD")
    before = _git(root, "rev-parse", "--verify", "--quiet", TAKEN) or _git(root, "rev-parse", "--verify", "ORIG_HEAD")
    if head is None or before is None:
        return []
    old, new = before.strip(), head.strip()
    if old == new or _git(root, "merge-base", "--is-ancestor", old, new) is None:
        told = ["Nothing new since your last `git take`."] if old == new else []
    else:
        lines = new_lines(
            _git(root, "show", f"{old}:{CHANGELOG}") or "", _git(root, "show", f"{new}:{CHANGELOG}") or ""
        )
        told = (
            ["New since your last `git take`:", *lines, ""] if lines else ["Nothing new that you notice in the game."]
        )
    _ = _git(root, "update-ref", TAKEN, new)
    return told
