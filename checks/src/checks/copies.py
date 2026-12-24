"""SHA-1: a third copy of the same code is refused. The program jscpd finds the pairs."""

import json
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.problem import Problem
from checks.settings import BORROWED_FILE, COPY_LANGUAGES, COPY_MIN_LINES, COPY_MIN_TOKENS, COPY_REFUSED_PLACES


class _Part(TypedDict):
    name: str
    start: int
    end: int


class _Pair(TypedDict):
    firstFile: _Part
    secondFile: _Part


class _Report(TypedDict):
    duplicates: list[_Pair]


@dataclass(frozen=True, order=True)
class Place:
    """Some lines of a file."""

    path: str
    start: int
    end: int

    def same_code(self, other: "Place") -> bool:
        """Say whether two places in one file cover mostly the same lines."""
        shared = min(self.end, other.end) - max(self.start, other.start) + 1
        shorter = min(self.end - self.start, other.end - other.start) + 1
        return self.path == other.path and shared * 2 > shorter


def _pairs(context: Context) -> Iterator[tuple[Place, Place]]:
    with tempfile.TemporaryDirectory() as folder:
        command = [
            *(tool("jscpd"), ".", "--silent", "--no-tips", "--no-gitignore", "--reporters", "json", "--output", folder),
            *("--format", ",".join(COPY_LANGUAGES), "--ignore", ".venv/**,.git/**,borrowed/*/**"),
            *(
                "--min-tokens",
                str(COPY_MIN_TOKENS),
                "--min-lines",
                str(COPY_MIN_LINES),
                "--max-lines",
                "1000000",
                "--max-size",
                "100mb",
            ),
        ]
        _ = run(command, context.tree.root)
        report = cast("_Report", json.loads((Path(folder) / "jscpd-report.json").read_text(encoding="utf-8")))
    for pair in report["duplicates"]:
        parts = (pair["firstFile"], pair["secondFile"])
        first, second = (Place(Path(part["name"]).as_posix(), part["start"], part["end"]) for part in parts)
        yield first, second


def _groups(pairs: Iterator[tuple[Place, Place]]) -> list[list[Place]]:
    groups: list[list[Place]] = []
    for pair in pairs:
        group = next((g for g in groups if any(place.same_code(known) for place in pair for known in g)), None)
        if group is None:
            groups.append(list(pair))
        else:
            group += [place for place in pair if not any(place.same_code(known) for known in group)]
    return groups


def check(context: Context) -> Iterator[Problem]:
    """Report the third copy and each one after it."""
    known = set(context.tree.files)
    for group in _groups(_pairs(context)):
        places = sorted(place for place in group if place.path in known and not BORROWED_FILE.match(place.path))
        for place in places[COPY_REFUSED_PLACES - 1 :]:
            others = " and ".join(f"{other.path}:{other.start}" for other in places if other != place)
            message = f"These lines are also at {others}. Share them, or say in an exception why not."
            yield Problem(place.path, place.start, "SHA-1", message, last=place.end, exception="SHA-1")
