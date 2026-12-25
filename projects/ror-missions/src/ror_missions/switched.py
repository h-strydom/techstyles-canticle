"""Reads whether a local mod is switched on. Only the game writes that list."""

import json
from pathlib import Path
from typing import cast


def is_on(mods: Path, folder: str) -> bool:
    """Say whether the game already has this local mod switched on. A list that cannot be read says no."""
    try:
        found = cast("object", json.loads((mods / "mod-status.json").read_text(encoding="utf-8-sig")))
    except (FileNotFoundError, ValueError):
        return False
    listed = cast("dict[str, object]", found).get("Mods") if isinstance(found, dict) else None
    entries = cast("list[object]", listed) if isinstance(listed, list) else []
    wanted = f"local//{folder}".casefold()
    return any(
        str(entry.get("Path", "")).casefold() == wanted and entry.get("Enabled") is True
        for entry in (cast("dict[str, object]", each) for each in entries if isinstance(each, dict))
    )
