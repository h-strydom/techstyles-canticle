"""Puts a built mod into the game's local mods, and takes it out again.

A mod is ours only when it has our marker file. Its name proves nothing, and no other file of another mod is opened.
"""

import json
import time
from pathlib import Path
from typing import cast

MARKER = "canticle-install.json"
OURS = "Canticle"
FOREIGN = """There is a mod folder '{title}' that this command did not install, so it stays.
Rename or delete it, then try again: {folder}"""
HELD = """Windows does not let go of {folder}
Close the game and every window that shows this folder, then try again."""
TRIES, PAUSE = 5, 0.5  # A virus scanner of Windows holds new files for a moment.


class InstallError(Exception):
    """The mods cannot be changed, and the message says what to do."""


def _campaign_of(mod: Path) -> str:
    """Return the campaign of a mod of ours, and nothing for any other folder."""
    try:
        found = cast("object", json.loads((mod / MARKER).read_text(encoding="utf-8")))
    except (FileNotFoundError, NotADirectoryError, ValueError):
        return ""
    if not isinstance(found, dict):
        return ""
    values = cast("dict[str, object]", found)
    return str(values.get("campaign", "")) if values.get("installed_by") == OURS else ""


def ours(local: Path) -> dict[Path, str]:
    """Return the folders of our mods, each with its campaign."""
    if not local.is_dir():
        return {}
    return {mod: campaign for mod in sorted(local.iterdir()) if (campaign := _campaign_of(mod))}


def refuse_foreign(local: Path, title: str) -> None:
    """Stop when a folder has the name of our mod and is not ours."""
    target = local / title
    if target.exists() and not _campaign_of(target):
        raise InstallError(FOREIGN.format(title=title, folder=target))


def move(folder: Path, target: Path) -> None:
    """Move a folder within one drive, and wait a little when Windows still holds it."""
    for attempt in range(1, TRIES + 1):
        try:
            _ = folder.rename(target)
        except PermissionError as problem:
            if attempt == TRIES:
                raise InstallError(HELD.format(folder=folder)) from problem
            time.sleep(PAUSE * attempt)
        else:
            return


def put(built: Path, campaign: str, local: Path, aside: Path) -> None:
    """Replace our mod of this campaign with the built one. The old one goes to `aside`, and comes back on failure."""
    refuse_foreign(local, built.name)
    marker = json.dumps({"installed_by": OURS, "campaign": campaign})
    _ = (built / MARKER).write_text(marker + "\n", encoding="utf-8")
    moved: list[tuple[Path, Path]] = []
    try:
        for number, old in enumerate(mod for mod, of in ours(local).items() if of == campaign):
            holding = aside / f"old-{campaign}-{number}"
            move(old, holding)
            moved.append((holding, old))
        move(built, local / built.name)
    except (InstallError, OSError):
        for holding, old in moved:
            move(holding, old)
        raise
