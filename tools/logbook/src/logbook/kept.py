"""Which entries of a log folder are ours, and which of them are too many.

A start leaves a file `<stem>.log` and, when it has battles, a folder `<stem>` beside it. Nothing else is ever touched.
"""

import contextlib
import re
import shutil
from pathlib import Path

STARTS, BYTES = 50, 200 * 1024 * 1024
STEM = re.compile(r"\d{8}-\d{6}-\d+-(canticle|crucible|take|install)(-[\w.-]+)?")


def starts(folder: Path) -> dict[str, list[Path]]:
    """Give the entries of each start that stands in a folder, the oldest first."""
    found: dict[str, list[Path]] = {}
    for entry in sorted(folder.iterdir()):
        stem = entry.name.removesuffix(".log")
        if STEM.fullmatch(stem) and entry.is_dir() != entry.name.endswith(".log"):
            found.setdefault(stem, []).append(entry)
    return found


def _size(entry: Path) -> int:
    if entry.is_file():
        return entry.stat().st_size
    return sum(each.stat().st_size for each in entry.rglob("*") if each.is_file())


def beyond(sizes: list[int], most: int = STARTS, total: int = BYTES) -> int:
    """Say how many of the oldest go, for the sizes of the starts from the oldest. The newest one always stays."""
    keep, used = 0, 0
    for size in reversed(sizes):
        used += size
        if keep and (keep >= most or used > total):
            break
        keep += 1
    return len(sizes) - keep


def prune(folder: Path, most: int = STARTS, total: int = BYTES) -> None:
    """Delete the oldest starts beyond the limits."""
    with contextlib.suppress(OSError):
        found = list(starts(folder).values())
        for entries in found[: beyond([sum(map(_size, each)) for each in found], most, total)]:
            for entry in entries:
                if entry.is_dir():
                    shutil.rmtree(entry, ignore_errors=True)
                else:
                    entry.unlink(missing_ok=True)
