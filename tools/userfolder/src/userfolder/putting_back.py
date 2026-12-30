"""Puts back what a run took out. It never writes over a file or a value that is there by then."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from userfolder.bank import BankError, Profile, Record
from userfolder.bankfile import bank_file, load, save
from userfolder.record import DONE, HOME, LIST, Moved
from userfolder.record import load as load_list
from userfolder.removed import let_in


@dataclass
class Result:
    """What came back, and what stayed in the folder, with the reason."""

    folder: Path
    paths: int = 0
    values: int = 0
    not_back: list[str] = field(default_factory=list)


def waiting(profile: Path) -> list[Path]:
    """Return the dated folders that were not put back yet, the oldest first."""
    return sorted(folder for folder in (profile / HOME).glob("*") if (folder / LIST).is_file())


def named(profile: Path, name: str) -> Path | None:
    """Return the dated folder of this name, also one that was put back before."""
    folder = profile / HOME / name
    known = Path(name).name == name and any((folder / each).is_file() for each in (LIST, DONE))
    return folder if known else None


def _files_back(profile: Path, moved: Moved, result: Result) -> list[str]:
    left: list[str] = []
    for path in moved.paths:
        source, target = result.folder / path, profile / path
        if not os.path.lexists(source):
            continue  # The run was stopped before it moved this one, or it is back already.
        if os.path.lexists(target):
            left.append(path)
            result.not_back.append(f"{path}, because something else is there now")
            continue
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            _ = source.rename(target)
        except OSError as problem:  # The others must still come back.
            left.append(path)
            result.not_back.append(f"{path} ({problem})")
        else:
            result.paths += 1
    return left


def _values_back(profile: Path, moved: Moved, result: Result) -> list[Record]:
    """Add the values to the list in the file as it is now. The kept copy of the old file is never brought back."""
    if not moved.banks:
        return []
    file = bank_file(profile)
    if file is None:
        result.not_back.append("the saved values, because there is no Player.nfp")
        return moved.banks
    try:
        now = load(file)
        there = {record.name: record.value for record in now.records}
        new = tuple(record for record in moved.banks if record.name not in there)
        if new:
            save(file, Profile(now.head, now.records + new, now.tail))
    except (BankError, OSError) as problem:
        result.not_back.append(f"the saved values ({problem})")
        return moved.banks
    result.values = len(new)
    left = [record for record in moved.banks if there.get(record.name, record.value) != record.value]
    result.not_back += [f"the saved value {record.name}, because it has another value now" for record in left]
    return left


def put_back(profile: Path, folder: Path) -> Result:
    """Put back all that can come back from one dated folder, and close its run.

    Args:
        profile: the player's folder.
        folder: one of those that `waiting` or `named` returns.

    Returns:
        What came back, and what stays in the folder.
    """
    moved, result = load_list(folder), Result(folder)
    paths = _files_back(profile, moved, result)
    values = _values_back(profile, moved, result)
    if not paths:  # While a mod of ours is still out, `git take` must not build it again.
        let_in(profile / "mods", moved.campaigns)
    Moved(paths, moved.campaigns if paths else [], values).close(folder)
    return result
