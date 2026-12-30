"""Tells the owner after `git take` what a player notices, from the changelog, since the take before."""

import subprocess
from collections.abc import Iterator
from pathlib import Path

from ror_missions.live import live_campaigns

TAKEN = "refs/canticle/taken"  # Where the last take ended. Only this copy has it.
INSTALLED = "refs/canticle/installed"  # What the last install that worked was built from.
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
    published = {live.title for live in live_campaigns()}
    later = " (published: the online mod may not have this yet)"
    return [said for part, lines in parts.items() for said in ("", part + later if part in published else part, *lines)]


def version(root: Path = ROOT, of: str = "HEAD") -> str | None:
    """Return the number of a version: how many commits it holds. So it grows by itself with every update."""
    count = _git(root, "rev-list", "--count", of, "--")
    return count.strip() if count else None


def remember_installed(root: Path = ROOT) -> str:
    """Remember that this version is in the game now, and say so."""
    if (number := version(root)) is None or _git(root, "update-ref", INSTALLED, "HEAD") is None:
        return ""
    return f"You play version {number} now. Name it when you report something."


def still_installed(root: Path = ROOT) -> str:
    """Say which version stays in the game when an install did not work."""
    number = version(root, INSTALLED)
    return f"You still play version {number}." if number else ""


def news(root: Path = ROOT) -> list[str]:
    """Return what is new since the last take, and remember that it was told.

    The first time nobody remembered anything. Then it is what the merge of this take brought.
    """
    head = _git(root, "rev-parse", "HEAD")
    before = _git(root, "rev-parse", "--verify", "--quiet", TAKEN) or _git(root, "rev-parse", "--verify", "ORIG_HEAD")
    if head is None or before is None:
        return []
    old, new, number = before.strip(), head.strip(), version(root)
    if old == new:
        told = [f"Version {number}. Nothing new since your last `git take`."]
    elif _git(root, "merge-base", "--is-ancestor", old, new) is None:
        told = [f"Version {number}."]
    else:
        lines = new_lines(
            _git(root, "show", f"{old}:{CHANGELOG}") or "", _git(root, "show", f"{new}:{CHANGELOG}") or ""
        )
        steps = f"Version {number}. Your last `git take` was version {version(root, old)}."
        told = [f"{steps} New:", *lines, ""] if lines else [f"{steps} Nothing new that you notice in the game."]
    _ = _git(root, "update-ref", TAKEN, new)
    return told
