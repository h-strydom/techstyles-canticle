"""Remembers the campaigns that somebody took out, so that `git take` does not bring them back.

The list stands in `mods`, because the mods and their markers are gone by then.
"""

import json
from collections.abc import Iterable
from pathlib import Path
from typing import cast

LIST = "canticle-removed.json"


def taken_out(mods: Path) -> set[str]:
    """Return the campaigns that are to stay out. A list that cannot be read names none."""
    try:
        found = cast("object", json.loads((mods / LIST).read_text(encoding="utf-8")))
    except (FileNotFoundError, ValueError):
        return set()
    return {str(each) for each in cast("list[object]", found)} if isinstance(found, list) else set()


def _save(mods: Path, campaigns: set[str]) -> None:
    if not campaigns:
        (mods / LIST).unlink(missing_ok=True)
        return
    mods.mkdir(parents=True, exist_ok=True)
    _ = (mods / LIST).write_text(json.dumps(sorted(campaigns)) + "\n", encoding="utf-8")


def keep_out(mods: Path, campaigns: Iterable[str]) -> None:
    """Add campaigns to those that stay out."""
    _save(mods, taken_out(mods) | set(campaigns))


def let_in(mods: Path, campaigns: Iterable[str] | None) -> None:
    """Forget that these were taken out, or all of them."""
    _save(mods, set() if campaigns is None else taken_out(mods) - set(campaigns))
