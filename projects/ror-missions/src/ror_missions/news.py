"""Tells the owner after `git take` what a player notices: the versions of the changelog since the take before."""

import subprocess
from pathlib import Path

from ror_missions.changelog import CHANGELOG, KINDS, OLDER, Section, newest_first, sections
from ror_missions.live import live_campaigns

TAKEN = "refs/canticle/taken"  # Where the last take ended. Only this copy has it.
INSTALLED = "refs/canticle/installed"  # What the last install that worked was built from.
ROOT = Path(__file__).parents[4]
LATER = " (published: the online mod may not have this yet)"


def said_by_git(root: Path, *words: str) -> str | None:
    """Return what git says, or nothing when it refuses or is not there."""
    try:
        done = subprocess.run(["git", *words], cwd=root, capture_output=True, check=False, encoding="utf-8")
    except FileNotFoundError:
        return None
    return done.stdout if done.returncode == 0 else None


def printed(found: list[Section]) -> list[str]:
    """Return the sections as they stand in the file, and mark the lines about a published campaign."""
    published = [name for live in live_campaigns() for name in (live.title, *live.missions)]
    said: list[str] = []
    for section in found:
        if not section.kinds:
            continue
        said += ["", f"## {section.title}"]
        for kind in (each for each in KINDS if each in section.kinds):
            said += ["", f"### {kind}", ""]
            for line in section.kinds[kind]:
                about, colon, _ = line.partition(":")
                online = bool(colon) and any(name in about for name in published)
                said.append(line + LATER if online else line)
    return said


def _sections_at(root: Path, commit: str) -> list[Section]:
    older = said_by_git(root, "ls-tree", "--name-only", commit, "--", f"{OLDER}/") or ""
    texts = [said_by_git(root, "show", f"{commit}:{name}") or "" for name in (CHANGELOG, *older.splitlines())]
    return newest_first(section for text in texts for section in sections(text))


def version(root: Path = ROOT, of: str = "HEAD") -> str | None:
    """Return the number of a version: how many commits it holds. So it grows by itself with every update."""
    count = said_by_git(root, "rev-list", "--count", of, "--")
    return count.strip() if count else None


def remember_installed(root: Path = ROOT) -> str:
    """Remember that this version is in the game now, and say so."""
    if (number := version(root)) is None or said_by_git(root, "update-ref", INSTALLED, "HEAD") is None:
        return ""
    return f"You play version {number} now. Name it when you report something."


def still_installed(root: Path = ROOT) -> str:
    """Say which version stays in the game when an install did not work."""
    number = version(root, INSTALLED)
    return f"You still play version {number}." if number else ""


def _since(root: Path, old: str, new: str) -> list[str]:
    before = version(root, old)
    steps = f"Version {version(root)}. Your last `git take` was version {before}."
    found = [each for each in _sections_at(root, new) if each.number is None or each.number > int(before or 0)]
    lines = printed(found)
    return [f"{steps} New:", *lines, ""] if lines else [f"{steps} Nothing new that you notice in the game."]


def news(root: Path = ROOT) -> list[str]:
    """Return what is new since the last take, and remember that it was told.

    The first time nobody remembered anything. Then it is what the merge of this take brought.
    """
    head = said_by_git(root, "rev-parse", "HEAD")
    before = said_by_git(root, "rev-parse", "--verify", "--quiet", TAKEN)
    before = before or said_by_git(root, "rev-parse", "--verify", "ORIG_HEAD")
    if head is None or before is None:
        return []
    old, new = before.strip(), head.strip()
    if old == new:
        told = [f"Version {version(root)}. Nothing new since your last `git take`."]
    elif said_by_git(root, "merge-base", "--is-ancestor", old, new) is None:
        told = [f"Version {version(root)}."]
    else:
        told = _since(root, old, new)
    _ = said_by_git(root, "update-ref", TAKEN, new)
    return told
