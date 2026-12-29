"""Makes up what the game would write for a match of the bench."""

import shutil
import struct
from collections.abc import Callable
from pathlib import Path

from crucible.bench.group import CONTROL, Chosen, choose, matches
from crucible.bench.measures import AGE
from crucible.bench.plan import Line, Plan, plan
from crucible.civs.load import DATA, Catalogue

MARK = 123456
GAME = "101.103.57257"
STAGES = range(5)

type Reading = Callable[[Line, int], float | None]


def planned(catalogue: Catalogue, name: str, *, twisted: bool = False) -> Plan:
    key, version = name.split(":")
    chosen = choose(catalogue, key, version)
    assert isinstance(chosen, Chosen), chosen
    (match,) = matches([chosen])
    return plan(catalogue, match, "canticle-bench-1", MARK, frozenset({name} if twisted else ()))


def content(found: Plan, reading: Reading, mark: int = MARK) -> bytes:
    """Write the file of a match. `reading` gives each number, or None for a line that the game left out."""
    parts = [struct.pack("<3i", 7342, 1, mark)]
    for stage in STAGES:
        for number, line in enumerate(found.lines):
            value = float(max(stage - 1, 0)) if line.key.kind == AGE else reading(line, stage)
            if value is not None:
                parts.append(struct.pack("<iif", number, stage, value))
        parts.append(struct.pack("<iif", -1, stage, 0.0))
    return b"".join(parts)


def given(change: Callable[[float], float], base: float = 1.0, from_stage: int = 1) -> Reading:
    """Read `base` for the control and before anything is given, and the changed number after."""

    def reading(line: Line, stage: int) -> float:
        return base if line.player == CONTROL or stage < from_stage else change(base)

    return reading


def repository(folder: Path) -> tuple[Path, Path]:
    """Make an empty repository with a current build, and a copy of the data."""
    findings = folder / "research" / "findings"
    findings.mkdir(parents=True)
    _ = (findings / "README.md").write_text(f"Current build: {GAME}\n", encoding="utf-8")
    data = folder / "data"
    _ = shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("proofs"))
    return folder, data
