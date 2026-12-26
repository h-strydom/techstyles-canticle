"""Finds the matches of an experiment: their lines in git, and the records that belong to them outside git."""

import hashlib
import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

from matches.match import COMPUTER_ORDERS
from matches.state import Record, Value, read
from matches.store import experiment_lines

# The beginnings of two notes of the runner.
STOOD_STILL = "The computer of the game stood still"
WRONG_SPEED = "The match ran at speed"


class EvidenceError(Exception):
    """A match cannot be used as it is stored. A person has to look."""


@dataclass(frozen=True)
class Played:
    """One match that was played to its end, with what the script of the test recorded."""

    name: str
    speed: int
    notes: tuple[str, ...]
    records: tuple[Record, ...]
    answered: dict[int, int] = field(default_factory=dict)  # by the mark of a match: what the program outside says
    computer_orders: int | None = None  # in its recording. None when nobody counted them

    @property
    def frozen(self) -> bool:
        """Whether the computer of the game stood still meanwhile."""
        return any(note.startswith(STOOD_STILL) for note in self.notes)

    @property
    def wrong_speed(self) -> bool:
        """Whether the runner could not set the speed of the batch."""
        return any(note.startswith(WRONG_SPEED) for note in self.notes)

    def values(self, name: str) -> list[tuple[Value, ...]]:
        """Return the values of all records with a name."""
        return [record.values for record in self.records if record.name == name]

    def numbers(self, name: str) -> list[tuple[int, ...]]:
        """Return the same for records that hold only whole numbers.

        Raises:
            EvidenceError: One holds something else.
        """
        found = self.values(name)
        if not all(isinstance(value, int) for values in found for value in values):
            raise EvidenceError(f"{self.name}: a record {name} holds more than whole numbers.")
        return cast("list[tuple[int, ...]]", found)


@dataclass(frozen=True)
class Verdict:
    """What the plan says about the numbers."""

    outcome: str  # pass, fail or undecided
    why: str


def _records(line: dict[str, object], store: Path) -> tuple[str, tuple[Record, ...]]:
    files = cast("dict[str, str]", line["files"])
    names = [name for name in files if name.endswith("-state.xsdat")]
    if len(names) != 1:
        raise EvidenceError(f"The match that started at {line['started']} has {len(names)} files of its script.")
    name = names[0].removesuffix("-state.xsdat")
    content = (store / name / names[0]).read_bytes()
    if hashlib.sha256(content).hexdigest() != files[names[0]]:
        raise EvidenceError(f"{names[0]} is not the file that the line of its match names (RUN-8).")
    found = read(content)
    if found.cut:
        raise EvidenceError(f"{names[0]} is cut, so records are missing.")
    return name, found.records


def _answered(outputs: Sequence[Path]) -> dict[int, int]:
    """Read what the program outside printed at its end."""
    found: dict[int, int] = {}
    for path in outputs:
        counts = cast("dict[str, dict[str, int]]", json.loads(path.read_text("utf-8")))["answered"]
        found |= {int(mark): count for mark, count in counts.items()}
    return found


def load(folder: Path, store: Path, batches: Sequence[str], outputs: Sequence[Path] = ()) -> list[Played]:
    """Read all matches of these batches that are not void.

    Args:
        folder: The folder of the experiment, with the lines of its matches.
        store: The folder outside git with the raw files of this experiment.
        batches: The names of the batches, such as `speed-2.json`. Trials are other batches.
        outputs: What the program outside printed, one file for each time that it ran.

    Raises:
        EvidenceError: A raw file is missing, cut or another one than its line says.
    """
    texts = [text for path in sorted(folder.glob("matches-*.jsonl")) for text in path.read_text("utf-8").splitlines()]
    found: list[Played] = []
    answered = _answered(outputs)
    for line in (cast("dict[str, object]", json.loads(text)) for text in texts):
        if line.get("batch") not in batches or line["result"] == "void":
            continue
        try:
            name, records = _records(line, store)
        except FileNotFoundError as error:
            raise EvidenceError(f"The match that started at {line['started']} has lost its raw file.") from error
        speed = cast("dict[str, int]", line["settings"])["speed"]
        notes = tuple(cast("list[str]", line.get("notes", [])))
        found.append(Played(name, speed, notes, records, answered, cast("int | None", line.get("computer_orders"))))
    return found


def spoiled(folder: Path) -> Verdict | None:
    """Say that an experiment is undecided when the computer players gave orders in any match, or return None.

    The runner stops there. Matches that were played after it, in whatever batch, do not mend it.
    """
    noisy = [line for line in experiment_lines(folder) if line.get("ended") == COMPUTER_ORDERS]
    if not noisy:
        return None
    return Verdict("undecided", f"the computer players gave orders to units in {len(noisy)} match(es)")


def middle(values: Iterable[float], part: float = 0.5) -> float:
    """Return the value below which this part of all values lies. None of them is between two values."""
    ordered = sorted(values)
    if not ordered:
        raise EvidenceError("There is nothing to take the middle of.")
    return ordered[min(int(len(ordered) * part), len(ordered) - 1)]


def gaps(match: Played) -> dict[str, float]:
    """Return the game milliseconds between two runs of the fast rule: the middle, and the longest 5%."""
    all_gaps = [length for length, count in match.numbers("gap") for _ in range(count)]
    return {"middle": middle(all_gaps), "longest 5%": middle(all_gaps, 0.95)}
