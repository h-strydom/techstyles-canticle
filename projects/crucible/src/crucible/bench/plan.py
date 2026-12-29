"""What one match of the bench reads: a numbered list of lines, and who got what."""

import json
from collections.abc import Set as AbstractSet
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TypedDict, cast

from crucible.bench.group import CONTROL, Match
from crucible.bench.measures import AGE, Key
from crucible.civs.load import Catalogue
from crucible.civs.offer import digest

_NONE: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Subject:
    """A version that a player of the match got. `twisted` expects a wrong value on purpose."""

    player: int
    key: str
    version: str
    effects: str
    twisted: bool = False


@dataclass(frozen=True)
class Line:
    """One number that the script reads for one player."""

    player: int
    key: Key


@dataclass(frozen=True)
class Plan:
    """One match. The number of a line is its place in `lines`."""

    name: str
    mark: int
    civilization: str
    watched: bool
    subjects: tuple[Subject, ...]
    lines: tuple[Line, ...]


def plan(catalogue: Catalogue, match: Match, name: str, mark: int, twisted: AbstractSet[str] = _NONE) -> Plan:
    """Give the plan of a match. `twisted` holds "key:version" of the versions to expect wrongly."""
    subjects: list[Subject] = []
    lines: dict[Line, None] = {}
    for player, chosen in match.players:
        for each in chosen:
            effects = digest(catalogue.piece(each.key).versions[each.version])
            wrong = f"{each.key}:{each.version}" in twisted
            subjects.append(Subject(player, each.key, each.version, effects, wrong))
            for who in (CONTROL, player):
                lines.update(dict.fromkeys(Line(who, m.key) for m in each.measures))
    for who in sorted({CONTROL, *(player for player, _ in match.players)}):
        lines[Line(who, Key(AGE))] = None
    return Plan(name, mark, match.civilization, match.watched, tuple(subjects), tuple(lines))


class _Line(TypedDict):
    player: int
    key: dict[str, object]


class Stored(TypedDict):
    """A plan as it stands in a file."""

    name: str
    mark: int
    civilization: str
    watched: bool
    subjects: list[dict[str, object]]
    lines: list[_Line]


def stored(found: Plan) -> str:
    """Write a plan as text, on one line."""
    return json.dumps(asdict(found), separators=(",", ":")) + "\n"


def from_stored(raw: Stored) -> Plan:
    """Turn what a file holds into a plan."""
    lines = tuple(Line(each["player"], Key(**each["key"])) for each in raw["lines"])  # pyright: ignore[reportArgumentType] written by `stored`
    subjects = tuple(Subject(**each) for each in raw["subjects"])  # pyright: ignore[reportArgumentType] written by `stored`
    return Plan(raw["name"], raw["mark"], raw["civilization"], raw["watched"], subjects, lines)


def load_plan(path: Path) -> Plan:
    """Read a plan file."""
    return from_stored(cast("Stored", json.loads(path.read_text(encoding="utf-8"))))
