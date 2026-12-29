"""What one match of the bench reads: a numbered list of lines, and who got what."""

import json
from collections.abc import Set as AbstractSet
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.bench.group import CONTROL, SHIFTED, WITHHELD, Match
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
    control: int = CONTROL
    withheld: bool = False  # Planned and read, but not given, on purpose.

    @property
    def trap(self) -> bool:
        """Say whether this one has to come out wrong."""
        return self.twisted or self.withheld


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
    civilizations: tuple[tuple[int, str], ...] = ()  # Of every player.


def plan(catalogue: Catalogue, match: Match, name: str, mark: int, twisted: AbstractSet[str] = _NONE) -> Plan:
    """Give the plan of a match. `twisted` holds "key:version" of the versions to expect wrongly."""
    subjects: list[Subject] = []
    lines: dict[Line, None] = {}
    controls = dict(match.controls)
    for player, chosen in match.players:
        control = controls.get(player, CONTROL)
        for each in chosen:
            version = effects_of(catalogue.piece(each.key), each.version)
            now = sent(catalogue, version)
            wrong = each.trap == SHIFTED or f"{each.key}:{each.version}" in twisted
            subjects.append(
                Subject(
                    player,
                    each.key,
                    each.version,
                    digest(version),
                    wrong,
                    now.delivered,
                    now.targets,
                    control,
                    each.trap == WITHHELD,
                )
            )
            for who in (control, player):
                lines.update(dict.fromkeys(Line(who, m.key) for m in each.measures))
    for who in sorted({number for each in subjects for number in (each.control, each.player)}):
        lines[Line(who, Key(AGE))] = None
    found = Plan(name, mark, match.civilization, match.watched, tuple(subjects), tuple(lines))
    return replace(found, civilizations=match.civilizations)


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
    civilizations: NotRequired[list[tuple[int, str]]]


def as_stored(found: Plan) -> dict[str, object]:
    """Give a plan as a file holds it. A subject names its `piece`: a scanner takes a "key" with text for a secret."""
    fields: list[dict[str, object]] = [asdict(each) for each in found.subjects]
    subjects = [{"piece" if name == "key" else name: value for name, value in each.items()} for each in fields]
    whole: dict[str, object] = dict(asdict(found))
    whole["subjects"] = subjects
    return whole


def stored(found: Plan) -> str:
    """Write a plan as text, on one line."""
    return json.dumps(as_stored(found), separators=(",", ":")) + "\n"


def from_stored(raw: Stored) -> Plan:
    """Turn what a file holds into a plan."""
    lines = tuple(Line(each["player"], Key(**each["key"])) for each in raw["lines"])  # pyright: ignore[reportArgumentType] written by `stored`
    named = [{"key" if name == "piece" else name: value for name, value in s.items()} for s in raw["subjects"]]
    subjects = tuple(Subject(**each) for each in named)  # pyright: ignore[reportArgumentType] written by `stored`
    probes = tuple(Key(**each) for each in raw["probes"])  # pyright: ignore[reportArgumentType] written by `stored`
    civilizations = tuple((number, civ) for number, civ in raw.get("civilizations", []))
    return Plan(raw["name"], raw["mark"], raw["civilization"], raw["watched"], subjects, lines, probes, civilizations)


def probing(found: Plan, probes: tuple[Key, ...]) -> Plan:
    """Add readings of the control to a plan."""
    lines = dict.fromkeys([*found.lines, *(Line(CONTROL, key) for key in probes)])
    return replace(found, lines=tuple(lines), probes=probes)


def load_plan(path: Path) -> Plan:
    """Read a plan file."""
    return from_stored(cast("Stored", json.loads(path.read_text(encoding="utf-8"))))
