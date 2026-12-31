"""Copies the logs to the folder of the player's choice, from a thread that nothing ever waits long for."""

import contextlib
import hashlib
import platform
import re
import shutil
import threading
from pathlib import Path
from typing import final

from logbook.kept import prune, starts

EVERY = 5.0  # seconds between two looks for what is new
LAST_WAIT = 1.5  # seconds that the end of a program waits for the last copy


def own_folder(local: Path) -> str:
    """Name the folder in the shared one for the logs of one folder of one computer.

    So the limit holds for each apart: the repository, the packed program and a second computer can share one folder.
    """
    mark = hashlib.sha256(str(local.resolve()).encode()).hexdigest()[:4]
    return f"{re.sub(r'[^A-Za-z0-9-]+', '-', platform.node()) or 'computer'}-{mark}"


def _copy(source: Path, target: Path, known: dict[Path, tuple[int, float]]) -> bool:
    have = source.stat()
    state = have.st_size, have.st_mtime
    if known.get(source) == state:
        return False
    got = target.stat() if target.exists() else None
    if got and got.st_size == have.st_size and got.st_mtime >= have.st_mtime - 2:  # FAT keeps even seconds
        known[source] = state
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(f"{target.name}.part")
    _ = shutil.copyfile(source, part)
    _ = part.replace(target)
    known[source] = state
    return True


def copy_new(local: Path, shared: Path, known: dict[Path, tuple[int, float]]) -> None:
    """Copy each file of our starts that is missing there or differs in size or is newer, the newest start first.

    `known` holds what was seen there, so that a slow folder is asked only about what changed here.

    Raises:
        OSError: the folder, or a file, cannot be written. What was not copied follows next time.
    """
    there = shared / own_folder(local)
    there.mkdir(parents=True, exist_ok=True)
    copied, failed = False, list[str]()
    for entries in reversed(starts(local).values()):
        for entry in entries:
            for source in (entry,) if entry.is_file() else sorted(p for p in entry.rglob("*") if p.is_file()):
                try:
                    copied = _copy(source, there / source.relative_to(local), known) or copied
                except OSError as error:
                    failed.append(f"{source.name}: {error}")
    if copied:
        prune(there)
    if failed:
        message = f"{len(failed)} not copied, the first {failed[0]}"
        raise OSError(message)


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
