"""The mark in a local mod that `ror-missions install` put into the game. Both tools read it."""

import json
from pathlib import Path
from typing import cast

MARKER = "canticle-install.json"


def campaign_of(mod: Path) -> str | None:
    """Return the campaign that the mark of a mod names, or nothing when it has no mark."""
    try:
        found = cast("object", json.loads((mod / MARKER).read_text(encoding="utf-8")))
    except (FileNotFoundError, NotADirectoryError, ValueError):
        return None
    named = cast("dict[str, object]", found).get("campaign") if isinstance(found, dict) else None
    return named if isinstance(named, str) else None
