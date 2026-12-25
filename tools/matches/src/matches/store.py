"""Keeps the raw files outside git, one line for each match in git, and a note about the match that runs."""

import contextlib
import hashlib
import json
import os
import sqlite3
from collections.abc import Generator
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import cast

from matches.plan import Batch


class StoreError(Exception):
    """What is stored does not belong to this batch."""


@dataclass
class Running:
    """The match that runs. It is written to a file, so that a stopped runner can go on."""

    batch: str
    commit: str
    folder: str
    started: str
    build: str
    versions: list[str]
    map_sha256: str
    script_sha256: str
    runner: str
    recordings_before: list[str]
    mark: int = 0  # that the script has to write
    keys_sent: bool = False  # those for the speed
    speed_checked: bool = False
    second: int = -1  # the last game second that was seen
    still: float = 0.0  # for how long no other one came, so that a new call goes on counting
    notes: list[str] = field(default_factory=list)


def sha256(content: bytes) -> str:
    """Return the hash as the lines of the matches show it."""
    return hashlib.sha256(content).hexdigest()


def now() -> datetime:
    """Return the time on the clock, with its zone."""
    return datetime.now().astimezone().replace(microsecond=0)


@dataclass(frozen=True)
class Store:
    """The folder outside git."""

    folder: Path

    @property
    def _note(self) -> Path:
        return self.folder / "running.json"

    @contextlib.contextmanager
    def alone(self) -> Generator[None]:
        """Keep every other runner out. The lock ends with the program, however that ends.

        A database holds it, because its locks work in the same way on Windows and Linux.

        Raises:
            StoreError: Another runner has it.
        """
        self.folder.mkdir(parents=True, exist_ok=True)
        with contextlib.ExitStack() as at_the_end:
            try:
                lock = sqlite3.connect(self.folder / "lock.db", timeout=0, isolation_level=None)
                _ = at_the_end.enter_context(contextlib.closing(lock))
                _ = lock.execute("BEGIN EXCLUSIVE")
            except sqlite3.OperationalError as error:
                raise StoreError(f"Another runner already runs, or its lock cannot be used: {error}.") from error
            yield

    def new_folder(self, batch: Batch) -> str:
        """Make the folder for one more match. A folder is never used twice."""
        place = self.folder / batch.path.parent.name
        place.mkdir(parents=True, exist_ok=True)
        number = 1
        while (path := place / f"{batch.path.stem}-{number:03}").exists():
            number += 1
        path.mkdir()
        return path.relative_to(self.folder).as_posix()

    def keep(self, running: Running, name: str, content: bytes) -> bytes:
        """Store one raw file of a match, and return what is stored.

        The first one stays, also when a stopped runner comes back with another picture. Nothing is
        written over (RUN-8).
        """
        found = self.kept(running, name)
        if found is None:
            _write(self._raw(running, name), content, self.folder / "unfinished.part")
        return content if found is None else found

    def kept(self, running: Running, name: str) -> bytes | None:
        """Return a raw file that is stored already."""
        path = self._raw(running, name)
        return path.read_bytes() if path.is_file() else None

    def _raw(self, running: Running, name: str) -> Path:
        folder = self.folder / running.folder
        return folder / f"{folder.name}-{name}"

    def hashes(self, running: Running) -> dict[str, str]:
        """Return the name and the hash of each raw file."""
        files = sorted((self.folder / running.folder).iterdir())
        return {path.name: sha256(path.read_bytes()) for path in files}

    def pictures(self) -> Path:
        """Return the folder for pictures of unknown screens."""
        return self.folder / "unknown"

    def remember(self, running: Running) -> None:
        """Write the note, or replace it."""
        self.folder.mkdir(parents=True, exist_ok=True)
        _write(self._note, json.dumps(asdict(running)).encode(), self.folder / "unfinished.part")

    def forget(self) -> None:
        """Remove the note, because its match has a line or never began."""
        self._note.unlink(missing_ok=True)

    def running(self, batch: Batch) -> Running | None:
        """Read the note.

        Raises:
            StoreError: The match belongs to another batch.
        """
        if not self._note.is_file():
            return None
        found = Running(**json.loads(self._note.read_text(encoding="utf-8")))  # pyright: ignore[reportAny] our own file
        experiment = found.folder.rpartition("/")[0]
        if (experiment, found.batch, found.commit) != (batch.path.parent.name, batch.name, batch.commit):
            text = f"A match of {experiment}/{found.batch} (plan {found.commit[:10]}) still runs."
            raise StoreError(f"{text} Finish that batch first, or see the README on how to drop it.")
        return found


def _write(path: Path, content: bytes, unfinished: Path) -> None:
    """Write a file whole or not at all: under another name first. That one has to be on the same disk."""
    _ = unfinished.write_bytes(content)
    with unfinished.open("r+b") as file:
        os.fsync(file.fileno())
    _ = unfinished.replace(path)


def _whole_lines(path: Path) -> list[str]:
    """Return the lines of a file with matches. A last one that was cut off is left out, and its match stored again.

    Raises:
        StoreError: Another line cannot be read.
    """
    texts = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for number, text in enumerate(texts, start=1):
        try:
            _ = cast("object", json.loads(text))
        except json.JSONDecodeError as error:
            if number == len(texts):
                return texts[:-1]
            raise StoreError(f"Line {number} of {path.name} cannot be read.") from error
    return texts


def experiment_lines(folder: Path) -> list[dict[str, object]]:
    """Return the lines of all batches of an experiment, from its folder."""
    files = sorted(folder.glob("matches-*.jsonl"))
    return [cast("dict[str, object]", json.loads(text)) for path in files for text in _whole_lines(path)]


def lines_of(batch: Batch) -> list[dict[str, object]]:
    """Return the lines of this batch that are stored beside its plan.

    Raises:
        StoreError: The batch changed after its first match, or a line cannot be read.
    """
    found = [line for line in experiment_lines(batch.path.parent) if line.get("batch") == batch.name]
    if any(line["plan"] != batch.commit for line in found):
        raise StoreError(f"{batch.name} changed after its first match (RUN-3). Make a new batch.")
    return found


def add_line(batch: Batch, line: dict[str, object]) -> Path:
    """Add the line of one match to the file of today."""
    path = batch.path.parent / f"matches-{now():%Y%m%d}.jsonl"
    texts = [*(_whole_lines(path) if path.is_file() else []), json.dumps(line)]
    _write(path, "".join(f"{text}\n" for text in texts).encode(), path.with_suffix(".part"))
    return path
