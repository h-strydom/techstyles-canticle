"""Says which mods in the game are ours to replace or to delete.

Ours is a folder with our marker that still has the name the marker says, and no file that we did not put there. A copy
under another name is its owner's. A folder without a marker, which somebody unpacked by hand, is ours only when it has
the name of the mod, one of our sounds, and no file that our build does not make.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from ror_missions.contents import files_in, fingerprint
from ror_missions.documents import campaign_slug

MARKER = "canticle-install.json"
OURS = "Canticle"
SOUND = "canticle_"  # The name of every sound of ours begins like this.
FORMER_NAMES: dict[str, tuple[str, ...]] = {}  # Folders that we gave a campaign before. A rename of ours adds here.
STAYS = """The mod folder '{title}' stays as it is, and nothing was changed. {why}
Rename the folder, or move your files out of it, then try again: {folder}"""
ADDED = "It holds a file that our mod does not have: {file}"
NO_SOUND = "This command did not install it, and it has none of our sound files, so it may be somebody else's."


class InstallError(Exception):
    """The mods cannot be changed, and the message says what to do."""


@dataclass(frozen=True)
class Old:
    """A mod of ours that is in the game."""

    folder: Path
    changed: bool  # A file differs from what we made, so it is kept and not deleted.


def names_of(title: str) -> list[str]:
    """Return every folder name that we gave this campaign."""
    return [title, *FORMER_NAMES.get(campaign_slug(title), ())]


def _files(mod: Path) -> dict[str, Path]:
    return {name: path for name, path in files_in(mod).items() if name != MARKER}


def write_marker(mod: Path, campaign: str) -> None:
    """Mark a built mod as ours, with its name and every file that it has."""
    marker = {
        "installed_by": OURS,
        "campaign": campaign,
        "folder": mod.name,
        "files": {name: fingerprint(path) for name, path in _files(mod).items()},
    }
    _ = (mod / MARKER).write_text(json.dumps(marker, indent=1) + "\n", encoding="utf-8")


def _listed(mod: Path) -> dict[str, object] | None:
    """Return the files that the marker lists, or nothing when this folder has no marker of its own."""
    try:
        found = cast("object", json.loads((mod / MARKER).read_text(encoding="utf-8")))
    except (FileNotFoundError, ValueError):
        return None
    values = cast("dict[str, object]", found) if isinstance(found, dict) else {}
    named = str(values.get("folder", "")).casefold() == mod.name.casefold()
    files = values.get("files")
    if values.get("installed_by") != OURS or not named or not isinstance(files, dict):
        return None
    return cast("dict[str, object]", files)


def _stays(mod: Path, why: str) -> InstallError:
    return InstallError(STAYS.format(title=mod.name, why=why, folder=mod))


def _nothing_added(mod: Path, there: dict[str, Path], ours: set[str]) -> None:
    added = sorted(there.keys() - ours)
    if added:
        raise _stays(mod, ADDED.format(file=there[added[0]].relative_to(mod).as_posix()))


def _looked_at(mod: Path, built: Path | None) -> Old | None:
    there = _files(mod)
    listed = _listed(mod)
    if listed is not None:
        _nothing_added(mod, there, set(listed))
        return Old(mod, any(fingerprint(path) != listed[name] for name, path in there.items()))
    if built is None:
        return None
    made = _files(built)
    _nothing_added(mod, there, set(made))
    if not any(name.rpartition("/")[2].startswith(SOUND) for name in there):
        raise _stays(mod, NO_SOUND)
    return Old(mod, any(fingerprint(path) != fingerprint(made[name]) for name, path in there.items()))


def inspect(mod: Path, built: Path | None) -> Old | None:
    """Look at a folder that has a name of ours. Nothing when there is none, or it has no marker and no `built`.

    `built` is the new mod that would take the place of a folder without a marker.

    Raises:
        InstallError: the folder holds what we must not delete, or cannot be read.
    """
    if not mod.is_symlink() and not mod.exists():
        return None
    try:
        if mod.is_symlink() or mod.is_junction() or not mod.is_dir():
            if built is None:
                return None
            raise _stays(mod, "It is a link or a file, and not a folder.")
        return _looked_at(mod, built)
    except OSError as problem:
        raise _stays(mod, f"It cannot be read: {problem}") from problem
