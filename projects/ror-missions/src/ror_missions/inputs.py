"""Sums up everything that a build depends on, so that a mod that is still right is not built again."""

import hashlib
import sys
from collections.abc import Iterable
from pathlib import Path

import ror_missions
import scenarios
import techtree
from ror_missions.kept import KEPT
from ror_missions.mod import game_files
from ror_missions.news import version

LOCK = KEPT.parents[1] / "uv.lock"  # It pins the version of every library.


def _tree(folder: Path) -> list[tuple[str, Path]]:
    found = (path for path in folder.rglob("*") if path.is_file() and "__pycache__" not in path.parts)
    return sorted((f"{folder.name}/{path.relative_to(folder).as_posix()}", path) for path in found)


def _summed(files: Iterable[tuple[str, Path]], start: str) -> str:
    total = hashlib.sha256(start.encode())
    for name, path in files:
        total.update(f"\0{name}\0{hashlib.sha256(path.read_bytes()).hexdigest()}".encode())
    return total.hexdigest()


def inputs_of(titles: Iterable[str], game: Path) -> list[str]:
    """Return one sum for each campaign. Names are relative, so a game that was moved is the same game."""
    packages = (Path(package.__path__[0]) for package in (ror_missions, scenarios, techtree))
    files = [each for folder in (*packages, KEPT) for each in _tree(folder)]
    ours = _summed([*files, (LOCK.name, LOCK)], f"{sys.version} {version()}")  # A mission says its version.
    return [
        _summed(((path.relative_to(game).as_posix(), path) for path in game_files(title, game)), ours)
        for title in titles
    ]
