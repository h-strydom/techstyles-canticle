"""What one match of the bench reads: a numbered list of lines, and who got what."""

import json
from collections.abc import Set as AbstractSet
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import TypedDict, cast

from crucible.bench.group import CONTROL, Match
from crucible.bench.measures import AGE, Key
from crucible.civs.load import Catalogue
from crucible.civs.offer import digest
from crucible.give.sent import sent
from crucible.give.take import effects_of

_NONE: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Subject:
    """A version that a player of the match got. `twisted` expects a wrong value on purpose."""

    player: int
    key: str
    version: str
    effects: str
    twisted: bool = False
    delivered: str = ""
    targets: str = ""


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
    probes: tuple[Key, ...] = ()  # Read for the control only, to learn what the game says. No piece hangs on them.


def plan(catalogue: Catalogue, match: Match, name: str, mark: int, twisted: AbstractSet[str] = _NONE) -> Plan:
    """Give the plan of a match. `twisted` holds "key:version" of the versions to expect wrongly."""
    subjects: list[Subject] = []
    lines: dict[Line, None] = {}
    for player, chosen in match.players:
        for each in chosen:
            version = effects_of(catalogue.piece(each.key), each.version)
            now = sent(catalogue, version)
            wrong = f"{each.key}:{each.version}" in twisted
            subjects.append(Subject(player, each.key, each.version, digest(version), wrong, now.delivered, now.targets))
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
    probes: list[dict[str, object]]


def stored(found: Plan) -> str:
    """Write a plan as text, on one line."""
    return json.dumps(asdict(found), separators=(",", ":")) + "\n"


def from_stored(raw: Stored) -> Plan:
    """Turn what a file holds into a plan."""
    lines = tuple(Line(each["player"], Key(**each["key"])) for each in raw["lines"])  # pyright: ignore[reportArgumentType] written by `stored`
    subjects = tuple(Subject(**each) for each in raw["subjects"])  # pyright: ignore[reportArgumentType] written by `stored`
    probes = tuple(Key(**each) for each in raw["probes"])  # pyright: ignore[reportArgumentType] written by `stored`
    return Plan(raw["name"], raw["mark"], raw["civilization"], raw["watched"], subjects, lines, probes)


def probing(found: Plan, probes: tuple[Key, ...]) -> Plan:
    """Add readings of the control to a plan."""
    lines = dict.fromkeys([*found.lines, *(Line(CONTROL, key) for key in probes)])
    return replace(found, lines=tuple(lines), probes=probes)


def load_plan(path: Path) -> Plan:
    """Read a plan file."""
    return from_stored(cast("Stored", json.loads(path.read_text(encoding="utf-8"))))
