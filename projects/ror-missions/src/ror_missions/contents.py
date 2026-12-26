"""Lists what a folder of a mod holds, so that nothing is deleted that nobody looked at."""

import hashlib
import os
from pathlib import Path

WINDOWS_OWN = frozenset({"thumbs.db", "desktop.ini"})  # Windows adds these by itself. They are nobody's work.


def files_in(folder: Path) -> dict[str, Path]:
    """Return all that is not a folder, by its path without regard to capitals, as Windows sees it.

    A link to a folder is listed too and not followed, because what is behind it is not part of the mod.

    Raises:
        OSError: a folder cannot be read.
    """
    found: dict[str, Path] = {}
    waiting = [folder]
    while waiting:
        with os.scandir(waiting.pop()) as entries:
            for entry in entries:
                path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False) and not entry.is_junction():
                    waiting.append(path)
                elif entry.name.casefold() not in WINDOWS_OWN:
                    found[path.relative_to(folder).as_posix().casefold()] = path
    return found


def fingerprint(path: Path) -> list[int | str]:
    """Return the size and SHA-256 of a file."""
    content = path.read_bytes()
    return [len(content), hashlib.sha256(content).hexdigest()]
