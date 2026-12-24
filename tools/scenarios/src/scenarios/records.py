"""The records about each condition, effect and setting: one file, partly measured and partly written by hand."""

import json
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import NotRequired, TypedDict, cast

type Json = int | float | str | list[Json] | dict[str, Json] | None


class NotesWouldBeLostError(Exception):
    """The file has notes on a record that the library does not offer any more."""


class Record(TypedDict):
    """What is known about one condition, effect or setting. An empty place is not known yet."""

    id: str
    kind: str
    name: str
    python: dict[str, Json]
    makers: NotRequired[Json]
    editor: NotRequired[Json]
    game: NotRequired[Json]
    findings: NotRequired[Json]


class Document(TypedDict):
    """The whole file.

    `makers` says which scenarios were counted, and `known` how many records of each kind have something in each place.
    """

    game: str
    library: str
    scenario_version: str
    makers: Json
    known: dict[str, dict[str, int]]
    records: list[Record]


def _with_notes(record: Record, old: Record | None) -> Record:
    """Return the new measurement together with the places that a person filled."""
    notes = old or record
    return {
        "id": record["id"],
        "kind": record["kind"],
        "name": record["name"],
        "python": record["python"],
        "makers": notes.get("makers"),
        "editor": notes.get("editor"),
        "game": notes.get("game"),
        "findings": notes.get("findings") or [],
    }


def _places(record: Record) -> dict[str, bool]:
    """Say which places of a record have something in them."""
    makers = record.get("makers")
    return {
        "python": not record["python"].get("problem"),
        "makers": bool(makers.get("used") if isinstance(makers, dict) else makers),
        "editor": bool(record.get("editor")),
        "game": bool(record.get("game")),
        "findings": bool(record.get("findings")),
    }


def _has_notes(record: Record) -> bool:
    return any(filled for place, filled in _places(record).items() if place != "python")


def _known(records: Iterable[Record]) -> dict[str, dict[str, int]]:
    counts: dict[str, Counter[str]] = {}
    for record in records:
        of_kind = counts.setdefault(record["kind"], Counter())
        of_kind.update({"records": 1, **{place: int(filled) for place, filled in _places(record).items()}})
    return {kind: dict(count) for kind, count in counts.items()}


def remake(path: Path, library: str, scenario_version: str, measured: list[Record]) -> Document:
    """Write the records to the file, and keep what stands there in every place but `python`.

    Raises:
        NotesWouldBeLostError: a record with notes is not among the measured ones. The file stays as it was.
    """
    before = cast("Document", json.loads(path.read_text("utf-8"))) if path.exists() else None
    old = {record["id"]: record for record in before["records"]} if before else {}
    gone = old.keys() - {record["id"] for record in measured}
    lost = sorted(name for name in gone if _has_notes(old[name]))
    if lost:
        raise NotesWouldBeLostError(f"The library has these no more, but they have notes: {', '.join(lost)}")
    records = [_with_notes(record, old.get(record["id"])) for record in measured]
    document: Document = {
        "game": "aoe2-de",
        "library": library,
        "scenario_version": scenario_version,
        "makers": before.get("makers") if before else None,
        "known": _known(records),
        "records": records,
    }
    text = json.dumps(document, indent=1, ensure_ascii=False)
    _ = path.write_text(f"{text}\n", "utf-8", newline="\n")
    return document
