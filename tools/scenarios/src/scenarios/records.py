"""The records about each condition, effect and setting: one file, partly measured and partly written by hand."""

import json
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import NotRequired, TypedDict, cast

type Json = int | float | str | list[Json] | dict[str, Json] | None


class NotesWouldBeLostError(Exception):
    """The library does not offer a record with notes any more, or its number now belongs to something else."""


class BrokenRecordsError(Exception):
    """The file with the records cannot be read, perhaps after a slip by hand."""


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
    """Return the new measurement together with everything that a person wrote, also in places of their own."""
    empty: dict[str, Json] = {"makers": None, "editor": None, "game": None, "findings": []}
    measured = {place: record[place] for place in ("id", "kind", "name", "python")}
    # The first line fixes the order of the places in the file.
    return cast("Record", cast("object", {**measured, **empty, **(old or {}), **measured}))


def _filled(place: Json) -> bool:
    """Say whether a place has something in it. `false` and 0 are answers too."""
    return isinstance(place, int | float) or bool(place)


def _places(record: Record) -> dict[str, bool]:
    """Say which places of a record have something in them."""
    return {
        "python": not record["python"].get("problem"),
        "makers": _filled(record.get("makers")),
        "editor": _filled(record.get("editor")),
        "game": _filled(record.get("game")),
        "findings": _filled(record.get("findings")),
    }


def _has_notes(record: Record) -> bool:
    measured = ("id", "kind", "name", "python")
    return any(_filled(cast("Json", place)) for name, place in record.items() if name not in measured)


def _known(records: Iterable[Record]) -> dict[str, dict[str, int]]:
    counts: dict[str, Counter[str]] = {}
    for record in records:
        of_kind = counts.setdefault(record["kind"], Counter())
        of_kind.update({"records": 1, **{place: int(filled) for place, filled in _places(record).items()}})
    return {kind: dict(count) for kind, count in counts.items()}


def _read(path: Path) -> Document | None:
    if not path.exists():
        return None
    try:
        return cast("Document", json.loads(path.read_text("utf-8")))
    except ValueError as problem:
        raise BrokenRecordsError(f"{path} is no JSON file: {problem}") from problem


def _refuse_to_lose_notes(old: dict[str, Record], measured: list[Record]) -> None:
    names = {record["id"]: record["name"] for record in measured}
    lost: list[str] = []
    for number, record in old.items():
        if _has_notes(record) and names.get(number) != record["name"]:
            lost.append(f"{number} is now called {names[number]}" if number in names else f"{number} is gone")
    if lost:
        raise NotesWouldBeLostError(f"Nothing was written, because these have notes: {', '.join(lost)}.")


def remake(path: Path, library: str, scenario_version: str, measured: list[Record]) -> Document:
    """Write the records to the file, and keep everything there that is not measured.

    Raises:
        NotesWouldBeLostError: a record with notes is gone, or has another name. The file stays as it was.
        BrokenRecordsError: the file is no JSON. It stays as it was.
    """
    before = _read(path)
    old = {record["id"]: record for record in before["records"]} if before else {}
    _refuse_to_lose_notes(old, measured)
    records = [_with_notes(record, old.get(record["id"])) for record in measured]
    new: Document = {
        "game": "aoe2-de",
        "library": library,
        "scenario_version": scenario_version,
        "makers": before.get("makers") if before else None,
        "known": _known(records),
        "records": records,
    }
    notes = {name: value for name, value in (before or {}).items() if name not in new}
    document = cast("Document", cast("object", {**notes, **new}))
    content = f"{json.dumps(document, indent=1, ensure_ascii=False)}\n".encode()
    _ = path.write_bytes(content)
    return document
