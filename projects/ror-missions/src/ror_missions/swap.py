"""Moves mods in and out of the game so that an old one is never lost, also when a run is stopped.

Everything is in `mods`, on one drive, so a folder moves in one step. An old mod waits in `canticle-old`, which nothing
clears, until the new one stands. Only a folder of a build with our note in it is deleted as a whole.
"""

import os
import shutil
import time
import uuid
from collections.abc import Callable, Generator, Sequence
from contextlib import contextmanager, suppress
from pathlib import Path

from ror_missions.installed import InstallError, Old, inspect

WAITING, KEPT_ASIDE, BUILD = "canticle-old", "canticle-kept", "canticle-build-"
NOTE = "canticle-work.txt"
HELD = """Windows does not let go of {folder}
Close the game and every window that shows this folder, then try again."""
STILL_THERE = "Your old mod is still here: {holding}\nTo use it again, move it to {folder}"
MANY = 5  # So many old copies take long enough to say so.
TRIES, PAUSE = 5, 0.5  # A virus scanner of Windows holds new files for a moment.

type Say = Callable[[str], None]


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


@contextmanager
def work_folder(mods: Path) -> Generator[Path]:
    """Give a new folder to build in, and clear it away afterwards.

    Not `tempfile`: on Windows it closes its folder to others, and a mod that is moved out of it stays closed.
    """
    work = mods / f"{BUILD}{uuid.uuid4().hex[:8]}"
    work.mkdir()
    try:
        _ = (work / NOTE).write_text("A build of Canticle. It can be deleted.\n", encoding="utf-8")
        yield work
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _new_place(base: Path, name: str) -> Path:
    """Return a free path for a folder of this name, in a numbered folder of its own."""
    base.mkdir(exist_ok=True)
    number = 1
    while (base / str(number)).exists():
        number += 1
    (base / str(number)).mkdir()
    return base / str(number) / name


def _tidy(base: Path) -> None:
    for folder in [*base.glob("*"), base]:
        with suppress(OSError):  # It is not empty, so it stays.
            folder.rmdir()


def _put_back(moved: list[tuple[Path, Old]], say: Say) -> None:
    for holding, old in moved:
        if not holding.exists():
            continue
        try:
            move(holding, old.folder)
        except (InstallError, OSError, KeyboardInterrupt):  # Go on: every other one must be tried.
            say(STILL_THERE.format(holding=holding, folder=old.folder))


def _retire(mods: Path, holding: Path, old: Old, say: Say) -> None:
    """Delete an old mod whose place is taken over, or keep it when somebody changed it."""
    try:
        if old.changed:
            kept = _new_place(mods / KEPT_ASIDE, holding.name)
            move(holding, kept)
            say(f"You had changed files in '{holding.name}', so your copy is kept here: {kept}")
        else:
            with work_folder(mods) as trash:
                move(holding, trash / "old")
    except (InstallError, OSError):
        say(f"The old mod could not be cleared away. It is here: {holding}")


def exchange(mods: Path, olds: Sequence[Old], new: tuple[Path, Path] | None, say: Say) -> None:
    """Take out the old mods, and move the new one from its first path to its second.

    Whatever stops this before the new one stands, the old ones go back, and `say` gets the place of each that cannot.
    """
    moved: list[tuple[Path, Old]] = []
    try:
        for old in olds:
            holding = _new_place(mods / WAITING, old.folder.name)
            moved.append((holding, old))  # Before the move, so that a stop right after it is seen.
            move(old.folder, holding)
        if new:
            move(*new)
    except BaseException:
        if new is None or new[0].exists():
            _put_back(moved, say)
        else:  # The new one stands already, so the old ones cannot go back.
            for holding, old in moved:
                say(STILL_THERE.format(holding=holding, folder=old.folder))
        _tidy(mods / WAITING)
        raise
    for holding, old in moved:
        _retire(mods, holding, old, say)
    _tidy(mods / WAITING)


def kept_copies(mods: Path) -> list[Path]:
    """Name the old mods that are kept aside."""
    return sorted((mods / KEPT_ASIDE).glob("*/*"))


def _clear_kept(mods: Path, say: Say) -> None:
    """Clear away the copies that nobody changed. Earlier versions kept one at nearly every install."""
    cleared, found = 0, kept_copies(mods)
    if len(found) > MANY:
        say(f"Looking through {len(found)} old copies of mods. This can take a while.")
    for kept in found:
        with suppress(InstallError, OSError):  # A file was added to it, or Windows holds it: it stays.
            old = inspect(kept, None)
            if old and not old.changed:
                with work_folder(mods) as trash:
                    move(kept, trash / "old")
                cleared += 1
    _tidy(mods / KEPT_ASIDE)
    if cleared:
        say(f"Cleared away {cleared} old copies that you had not changed.")


def recover(mods: Path, say: Say, *, dry_run: bool) -> None:
    """Deal with what a stopped run left: put an old mod back into an empty place, and clear away our builds."""
    for holding in sorted((mods / WAITING).glob("*/*")):
        target = mods / "local" / holding.name
        if os.path.lexists(target):
            say(f"An earlier run was stopped. An older mod is still here, delete it when you do not need it: {holding}")
        elif dry_run:
            say(f"An earlier run was stopped. Would put this mod back: {holding}")
        else:
            target.parent.mkdir(exist_ok=True)
            move(holding, target)
            say(f"An earlier run was stopped. The mod that it had taken out is back: {target}")
    if dry_run:
        return
    _tidy(mods / WAITING)
    for work in mods.glob(f"{BUILD}*"):
        if (work / NOTE).is_file():
            shutil.rmtree(work, ignore_errors=True)
    _clear_kept(mods, say)
