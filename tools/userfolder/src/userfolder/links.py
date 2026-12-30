"""Walks folders without ever following a link or a junction, so nothing outside the player's folder is touched."""

from collections.abc import Iterator
from pathlib import Path


def is_link(path: Path) -> bool:
    """Say whether this leads elsewhere: a link, or a junction of Windows."""
    return path.is_symlink() or path.is_junction()


def entries(folder: Path) -> list[Path]:
    """Return what stands in a folder, links too. A folder that is not there holds nothing."""
    return sorted(folder.iterdir()) if folder.is_dir() else []


def files(folder: Path) -> Iterator[Path]:
    """Give every file below a folder, and none behind a link."""
    for each in entries(folder):
        if is_link(each):
            continue
        if each.is_dir():
            yield from files(each)
        else:
            yield each


def below(root: Path, *parts: str) -> Path | None:
    """Return the folder at these parts below the root, or nothing when a part is a link or no folder."""
    folder = root
    for part in parts:
        folder /= part
        if is_link(folder) or not folder.is_dir():
            return None
    return folder
