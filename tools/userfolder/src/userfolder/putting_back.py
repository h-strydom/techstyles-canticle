"""Puts back what the last run took out. It never writes over a file or a value that is there by then."""

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from userfolder.bank import Profile, Record
from userfolder.bankfile import NAME, bank_file, load, save
from userfolder.record import BEFORE, DONE, HOME, LIST, Moved
from userfolder.record import load as load_list
from userfolder.removed import let_in


@dataclass
class Result:
    """What came back, and what stayed because something else is in its place."""

    folder: Path
    paths: int = 0
    values: int = 0
    in_the_way: list[str] = field(default_factory=list)


def waiting(profile: Path) -> list[Path]:
    """Return the dated folders that still hold something, the oldest first."""
    return sorted(folder for folder in (profile / HOME).glob("*") if (folder / LIST).is_file())


def _files_back(profile: Path, moved: Moved, result: Result) -> list[str]:
    left: list[str] = []
    for path in moved.paths:
        source, target = result.folder / path, profile / path
        if not os.path.lexists(source):
            continue  # The run was stopped before it moved this one, or it is back already.
        if os.path.lexists(target):
            left.append(path)
            result.in_the_way.append(path)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        _ = source.rename(target)
        result.paths += 1
    return left


def _values_back(profile: Path, moved: Moved, result: Result) -> list[Record]:
    if not moved.banks:
        return []
    file = bank_file(profile)
    if file is None:
        target = profile / "profile" / NAME
        if os.path.lexists(target) or not (result.folder / BEFORE).is_file():
            result.in_the_way.append(f"profile/{NAME}")
            return moved.banks
        target.parent.mkdir(exist_ok=True)
        _ = shutil.copy2(result.folder / BEFORE, target)
        result.values = len(moved.banks)
        return []
    now = load(file)
    there = {record.name: record.value for record in now.records}
    new = tuple(record for record in moved.banks if record.name not in there)
    if new:
        save(file, Profile(now.head, now.records + new, now.tail))
    result.values = len(new)
    left = [record for record in moved.banks if there.get(record.name, record.value) != record.value]
    result.in_the_way += [f"the saved value {record.name}" for record in left]
    return left


def put_back(profile: Path, folder: Path) -> Result:
    """Put back what one dated folder holds.

    Args:
        profile: the player's folder.
        folder: one of those that `waiting` returns.

    Returns:
        What came back, and what is in the way.

    Raises:
        BankError: Player.nfp has another form now.
        OSError: a file could not be moved. Run it again.
    """
    moved, result = load_list(folder), Result(folder)
    left = Moved(_files_back(profile, moved, result), [], _values_back(profile, moved, result))
    let_in(profile / "mods", moved.campaigns)
    if left.paths or left.banks:
        left.save(folder)
    else:
        _ = (folder / LIST).rename(folder / DONE)
    return result
