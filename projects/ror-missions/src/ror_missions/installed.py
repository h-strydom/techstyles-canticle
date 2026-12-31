"""Says which mods in the game are ours to replace or to delete.

Ours is a folder with our marker that still has the name the marker says, and no file that we did not put there. A copy
under another name is its owner's. A folder without a marker, which somebody unpacked by hand, is ours only when it has
the name of the mod, one of our sounds, and no file that our build does not make.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import logbook
from ror_missions.contents import files_in, fingerprint
from ror_missions.documents import campaign_slug
from userfolder.marker import MARKER

OURS = "Canticle"
SOUND = "canticle_"  # The name of every sound of ours begins like this.
REWRITTEN = "info.json"  # The game writes it anew when it lists its mods, so a difference there is nobody's work.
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
    changed: bool  # Somebody changed a file, so it is kept and not deleted.


def names_of(title: str) -> list[str]:
    """Return every folder name that we gave this campaign."""
    return [title, *FORMER_NAMES.get(campaign_slug(title), ())]


def _files(mod: Path) -> dict[str, Path]:
    return {name: path for name, path in files_in(mod).items() if name != MARKER}


def write_marker(mod: Path, campaign: str, inputs: str, version: str | None = None) -> None:
    """Mark a built mod as ours, with its name, what it was built from, and every file that it has."""
    marker = {
        "installed_by": OURS,
        "campaign": campaign,
        "folder": mod.name,
        "inputs": inputs,
        "version": version,
        "files": {name: fingerprint(path) for name, path in _files(mod).items()},
    }
    _ = (mod / MARKER).write_text(json.dumps(marker, indent=1) + "\n", encoding="utf-8")


def _marker(mod: Path) -> dict[str, object] | None:
    """Return the marker, or nothing when this folder has no marker of its own."""
    try:
        found = cast("object", json.loads((mod / MARKER).read_text(encoding="utf-8")))
    except (FileNotFoundError, ValueError):
        return None
    values = cast("dict[str, object]", found) if isinstance(found, dict) else {}
    named = str(values.get("folder", "")).casefold() == mod.name.casefold()
    if values.get("installed_by") != OURS or not named or not isinstance(values.get("files"), dict):
        return None
    return values


def installed_version(mod: Path) -> str:
    """Return the version that our marker names. Nothing for a folder without one, or an older install."""
    try:
        marker = _marker(mod)
    except OSError:
        return ""
    return str((marker or {}).get("version") or "")


def _stays(mod: Path, why: str) -> InstallError:
    return InstallError(STAYS.format(title=mod.name, why=why, folder=mod))


def _nothing_added(mod: Path, there: dict[str, Path], ours: set[str]) -> None:
    added = sorted(there.keys() - ours)
    if added:
        raise _stays(mod, ADDED.format(file=there[added[0]].relative_to(mod).as_posix()))


def added_files(mod: Path) -> list[str]:
    """Name the files in a mod of ours that we did not put there. None when the folder cannot be read."""
    try:
        marker, there = _marker(mod), _files(mod)
    except OSError:
        return []
    if marker is None:
        return []
    added = there.keys() - cast("dict[str, object]", marker["files"]).keys()
    return sorted(there[name].relative_to(mod).as_posix() for name in added)


def _differs(mod: Path, there: dict[str, Path], made: dict[str, object]) -> bool:
    """Say whether a file is not as we made it, and write into the log which and how."""
    changed = [name for name, path in there.items() if name != REWRITTEN and fingerprint(path) != made[name]]
    for name in changed:
        size = there[name].stat().st_size
        logbook.event("differs from what we made", mod=mod.name, file=name, size=size, path=there[name])
    return bool(changed)


def _looked_at(mod: Path, built: Path | None) -> Old | None:
    there = _files(mod)
    marker = _marker(mod)
    if marker is not None:
        listed = cast("dict[str, object]", marker["files"])
        _nothing_added(mod, there, set(listed))
        return Old(mod, _differs(mod, there, listed))
    if built is None:
        return None
    made = _files(built)
    _nothing_added(mod, there, set(made))
    if not any(name.rpartition("/")[2].startswith(SOUND) for name in there):
        raise _stays(mod, NO_SOUND)
    return Old(mod, _differs(mod, there, {name: fingerprint(made[name]) for name in there.keys() - {REWRITTEN}}))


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


def is_current(mod: Path, inputs: str) -> bool:
    """Say whether this is our mod, built from exactly these inputs, with every file as we made it.

    Raises:
        InstallError: as `inspect`.
    """
    old = inspect(mod, None)
    if old is None or old.changed:
        return False
    marker = _marker(mod)
    if marker is None or marker.get("inputs") != inputs:
        return False
    return set(cast("dict[str, object]", marker["files"])) == set(_files(mod))
