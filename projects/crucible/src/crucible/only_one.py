"""One Crucible at a time, or two would write over each other's save. The system frees the lock if the program dies."""

import contextlib
import sys
from collections.abc import Generator
from pathlib import Path

if sys.platform == "win32":
    import msvcrt

    def _lock(number: int) -> None:
        msvcrt.locking(number, msvcrt.LK_NBLCK, 1)

else:
    import fcntl

    def _lock(number: int) -> None:
        fcntl.flock(number, fcntl.LOCK_EX | fcntl.LOCK_NB)


class AlreadyRunningError(Exception):
    """The lock cannot be had. The message says why."""


@contextlib.contextmanager
def held(folder: Path) -> Generator[None]:
    """Hold the lock of this folder for as long as the block runs.

    Raises:
        AlreadyRunningError: another program holds it, or the folder cannot be used.
    """
    try:
        folder.mkdir(parents=True, exist_ok=True)
        file = (folder / "running.lock").open("ab")
    except OSError as error:
        raise AlreadyRunningError(f"Crucible cannot use its folder {folder}: {error}") from error
    with file:
        try:
            _lock(file.fileno())
        except OSError as error:
            raise AlreadyRunningError("Crucible is open already. Use that window, or close it first.") from error
        yield
