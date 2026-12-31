"""This copy of the repository: its version, what it can take, and the commands that stay its own."""

import shutil
import subprocess
from pathlib import Path
from typing import TextIO, cast

import logbook
from canticle.options import TYPED
from ror_missions.news import ROOT, said_by_git, version

THERE = "refs/remotes/agents/main"  # Where `git take` takes from, as far as the last fetch saw it.
DEV = (
    ("uv run check", "all checks and tests"),
    ("uv run check --setup", "set up the commit hooks, once for each copy"),
    ("uv run check --staged", "the quick checks on what is staged"),
    ("uv run ruff format", "put Python in our format"),
    ("uv run check --format", "put TypeScript and CSS in our format"),
    ("uv run catalogue", "show the shared parts of the screens"),
    ("uv run pages", "build the screens"),
    ("uv run ror-missions --help", "build and test missions"),
)


def summary(root: Path = ROOT) -> str:
    """Say the version, and whether a newer one is known without asking the network."""
    number = version(root)
    said = f"Canticle, version {number}." if number else "Canticle, version unknown (no git here)."
    newer = said_by_git(root, "rev-list", "--count", f"HEAD..{THERE}", "--") if number else None
    if newer and int(newer):
        said += f" Version {version(root, THERE)} is there to take: {TYPED} update"
    return said


def _run(words: list[str], root: Path) -> int:
    """Run a program, and print what it says, so that the log has it too."""
    logbook.event("run", words=" ".join(words))
    try:
        with subprocess.Popen(
            words, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"
        ) as running:
            for line in cast("TextIO", running.stdout):
                print(line, end="", flush=True)
    except FileNotFoundError:
        print(f"The program {words[0]} was not found.")
        return 2
    logbook.event("ran", words=" ".join(words), code=running.returncode)
    return running.returncode


def update(*, dry_run: bool, root: Path = ROOT) -> int:
    if not shutil.which("git"):
        print("There is no git here, so nothing can be taken. Install git, and open a new terminal.")
        return 2
    if not said_by_git(root, "config", "--get", "alias.take"):
        print("This copy has no `git take`. Update it with: git pull")
        return 2
    if dry_run:
        print("Would run: git take\nNothing was changed.")
        return 0
    return _run(["git", "take"], root)


def set_up(*, dry_run: bool, root: Path = ROOT) -> int:
    if dry_run:
        print("Would run: uv run check --setup\nNothing was changed.")
        return 0
    return _run(["uv", "run", "check", "--setup"], root)


def developer_commands() -> list[str]:
    width = max(len(command) for command, _ in DEV)
    return [f"{command:<{width}}  {what}" for command, what in DEV]
