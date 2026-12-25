"""Keeps the raw files outside git, one line for each match in git, and a note about the match that runs."""

import hashlib
import json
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
    speed_set: bool = False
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

    def new_folder(self, batch: Batch) -> str:
        """Make the folder for one more match. A folder is never used twice."""
        place = self.folder / batch.path.parent.name
        place.mkdir(parents=True, exist_ok=True)
        number = 1
        while (path := place / f"{batch.path.stem}-{number:03}").exists():
            number += 1
        path.mkdir()
        return path.relative_to(self.folder).as_posix()

    def keep(self, running: Running, name: str, content: bytes) -> None:
        """Store one raw file of a match. The name says to which match it belongs.

        Raises:
            StoreError: There is another file with this name. Nothing is written over (RUN-8).
        """
        folder = self.folder / running.folder
        path = folder / f"{folder.name}-{name}"
        if not path.exists():
            _ = path.write_bytes(content)
        elif path.read_bytes() != content:
            raise StoreError(f"{path.name} is there already, with other content.")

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
        new = self._note.with_suffix(".new")
        _ = new.write_text(json.dumps(asdict(running)), encoding="utf-8")
        _ = new.replace(self._note)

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
        if (found.batch, found.commit) != (batch.name, batch.commit):
            raise StoreError(
                f"A match of {found.batch} (plan {found.commit[:10]}) still runs. Finish that batch first."
            )
        return found


def lines_of(batch: Batch) -> list[dict[str, object]]:
    """Return the lines of this batch that are stored beside its plan.

    Raises:
        StoreError: The batch changed after its first match.
    """
    found: list[dict[str, object]] = []
    for path in sorted(batch.path.parent.glob("matches-*.jsonl")):
        for text in path.read_text(encoding="utf-8").splitlines():
            line = cast("dict[str, object]", json.loads(text))
            if line.get("batch") == batch.name:
                found.append(line)
    if any(line["plan"] != batch.commit for line in found):
        raise StoreError(f"{batch.name} changed after its first match (RUN-3). Make a new batch.")
    return found


def add_line(batch: Batch, line: dict[str, object]) -> Path:
    """Add the line of one match to the file of today."""
    path = batch.path.parent / f"matches-{now():%Y%m%d}.jsonl"
    with path.open("a", encoding="utf-8", newline="\n") as file:
        _ = file.write(json.dumps(line) + "\n")
    return path
