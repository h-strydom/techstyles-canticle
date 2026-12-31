"""Where the saves stand: one file each, and a recycle folder for what was deleted.

A save is named by the stem of its file. Such a name comes from here or from the folder, never from what a file holds.
"""

import os
import secrets
import time
from contextlib import suppress
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import final

from crucible.melee import save_file
from crucible.melee.save import Save

KEPT_DAYS = 30  # how long a deleted save stays in the recycle folder
ENDING = ".json"


@dataclass(frozen=True)
class Found:
    """What one file holds: a save, or why it cannot be read."""

    save: Save | None
    problem: str = ""


def _free(folder: Path, stem: str) -> Path:
    path, number = folder / f"{stem}{ENDING}", 1
    while path.exists():
        number += 1
        path = folder / f"{stem}-{number}{ENDING}"
    return path


@final
class Shelf:
    """The saves of one folder. With `sample`, those of made-up data, which never mix with the real ones."""

    def __init__(self, folder: Path, *, sample: bool = False) -> None:
        """Take the data folder. Nothing is made until something is written."""
        front = "sample-" if sample else ""
        self._saves, self._recycle = folder / f"{front}saves", folder / f"{front}recycle"
        self._single = folder / f"{front}save{ENDING}"  # the one save of before there were several

    def names(self) -> tuple[str, ...]:
        """Give the names of all saves."""
        return tuple(sorted(each.stem for each in self._saves.glob(f"*{ENDING}") if each.is_file()))

    def path(self, name: str) -> Path:
        """Give the file of a save that is here.

        Raises:
            KeyError: there is no save of this name.
        """
        if name not in self.names():
            raise KeyError(name)
        return self._saves / f"{name}{ENDING}"

    def read(self, name: str) -> Found:
        """Read one save. The file stays as it is, whatever it holds."""
        try:
            return Found(save_file.parse(self.path(name).read_bytes()))
        except save_file.NewerVersionError:
            return Found(None, "It was made by a newer Crucible.")
        except save_file.OtherVersionError:
            return Found(None, "It is of another version of Crucible.")
        except save_file.DAMAGE:
            return Found(None, "The file is damaged.")
        except OSError as error:
            return Found(None, f"The file cannot be opened: {error}")

    def _new(self) -> Path:
        return _free(self._saves, secrets.token_hex(6))

    def add(self, save: Save) -> str:
        """Write a save into a file of its own, and give its name.

        Raises:
            OSError: it could not be written.
        """
        path = self._new()
        save_file.write(save, path)
        return path.stem

    def recycle(self, name: str) -> None:
        """Move a save into the recycle folder. Its days there count from now.

        Raises:
            OSError: it could not be moved, and is still a save.
        """
        path = self.path(name)
        self._recycle.mkdir(parents=True, exist_ok=True)
        os.utime(path)
        _ = path.replace(_free(self._recycle, name))

    def sweep(self, now: float | None = None) -> None:
        """Remove what has been in the recycle folder for longer than `KEPT_DAYS`."""
        oldest = (now or time.time()) - KEPT_DAYS * 24 * 3600
        for each in self._recycle.glob(f"*{ENDING}"):
            with suppress(OSError):  # it is tried again at the next start
                if each.stat().st_mtime < oldest:
                    each.unlink()

    def adopt(self) -> None:
        """Make the one save of before the first of the saves. A damaged one moves too, and its row says so.

        When it moved but could not be written anew, it lacks only when it was played.

        Raises:
            OSError: it could not be moved, and stays where it was.
        """
        if not self._single.is_file():
            return
        played = datetime.fromtimestamp(self._single.stat().st_mtime, UTC).isoformat()
        self._saves.mkdir(parents=True, exist_ok=True)
        path = _free(self._saves, "first")
        _ = self._single.replace(path)
        found = self.read(path.stem)
        if found.save:
            with suppress(OSError):  # it has moved, and all it held is there
                save_file.write(replace(found.save, played=played), path)
