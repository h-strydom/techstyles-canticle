"""Copies the logs to the folder of the player's choice, from a thread that nothing ever waits long for."""

import contextlib
import shutil
import threading
from pathlib import Path
from typing import final

from logbook.kept import prune, starts

EVERY = 5.0  # seconds between two looks for what is new
LAST_WAIT = 1.5  # seconds that the end of a program waits for the last copy


def copy_new(local: Path, shared: Path, known: dict[Path, tuple[int, float]]) -> None:
    """Copy each file of our starts that is missing there or differs in size or is newer.

    `known` holds what was seen there, so that a slow folder is asked only about what changed here.

    Raises:
        OSError: the folder cannot be written. What was not copied follows next time.
    """
    shared.mkdir(parents=True, exist_ok=True)
    found = list(starts(local).values())
    copied = False
    for entries in found:
        for entry in entries:
            for source in (entry,) if entry.is_file() else sorted(p for p in entry.rglob("*") if p.is_file()):
                target = shared / source.relative_to(local)
                have = source.stat()
                state = have.st_size, have.st_mtime
                if known.get(source) == state:
                    continue
                got = target.stat() if target.exists() else None
                if got and got.st_size == have.st_size and got.st_mtime >= have.st_mtime - 2:  # FAT keeps even seconds
                    known[source] = state
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                part = target.with_name(f"{target.name}.part")
                _ = shutil.copyfile(source, part)
                _ = part.replace(target)
                known[source], copied = state, True
    if copied:
        prune(shared)


@final
class Mirror:
    """The thread that copies. It is a daemon, so a folder that hangs cannot keep the program alive."""

    def __init__(self, local: Path, shared: Path, every: float = EVERY) -> None:
        """Start copying."""
        self._local, self._shared, self._every = local, shared, every
        self._wake, self._done = threading.Event(), threading.Event()
        self._closing = False
        self.problem = ""  # why the last copy failed
        self._known: dict[Path, tuple[int, float]] = {}
        self._thread = threading.Thread(target=self._run, name="logbook-mirror", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while True:
            closing = self._closing
            try:
                copy_new(self._local, self._shared, self._known)
                self.problem = ""
            except OSError as error:
                self.problem = str(error)
            if closing:
                self._done.set()
                return
            _ = self._wake.wait(self._every)
            self._wake.clear()

    def close(self, patience: float = LAST_WAIT) -> None:
        """Ask for one last copy, and wait for it only a little."""
        self._closing = True
        self._wake.set()
        with contextlib.suppress(RuntimeError):
            _ = self._done.wait(patience)
