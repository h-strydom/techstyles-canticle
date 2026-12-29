"""What must not count: an unreadable class, a price after the game's rounding, and a proof that has gone stale."""

import json
from itertools import groupby
from pathlib import Path
from typing import cast

from bench_matches import content, given, planned, repository

from crucible.bench.group import CONTROL, Chosen, choose
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, judge
from crucible.bench.plan import Line, Plan
from crucible.bench.record import Places, record
from crucible.bench.result import read
from crucible.civs.load import load
from crucible.civs.offer import offered
from crucible.give.script import script
from crucible.give.versions import of_versions

ARMOUR = "burmese/elephant_armour:normal"
CASTLES = "franks/cheap_castles:normal"
SHEPHERDS = "britons/shepherds:normal"


def _said(found: Plan, data: bytes) -> str:
    (verdict,) = judge(load(), found, read(data, found.mark))
    return verdict.what


def test_armour_that_the_control_reads_below_nought_proves_nothing() -> None:
    found = planned(load(), ARMOUR)
    first = found.lines[0].key
    added = load().piece("burmese/elephant_armour").versions["normal"][0].value or 0

    def reading(line: Line, stage: int) -> float:
        base = -3.0 if line.key == first else 1.0
        undelivered = line.player == CONTROL or stage == 0 or line.key == first
        same_class = [
            e.value or 0
            for e in load().piece("burmese/elephant_armour").versions["normal"]
            if e.damage_class == ("melee" if line.key.damage_class == 4 else "pierce")
        ]
        return base if undelivered else base + (sum(same_class) or added)

    assert _said(found, content(found, reading)) == NOT_MEASURABLE


def test_a_price_may_be_rounded_once_for_each_multiplication() -> None:
    found = planned(load(), CASTLES)

    def reading(line: Line, stage: int) -> float:
        # Made up for wood too: a Castle costs none, and then the effect on wood would prove nothing.
        if line.player == CONTROL or stage < 3:
            return 650.0
        return 553.0 if stage == 3 else 488.0  # 650 * 0.85, rounded, then * 0.882, rounded.

    assert _said(found, content(found, reading)) == PROVEN


def _proven(tmp_path: Path) -> tuple[Path, Path]:
    found = planned(load(), SHEPHERDS)
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    _ = result.write_bytes(content(found, given(lambda rate: rate * 1.25)))
    _ = record(load(folder), found, result, load(folder).game, Places(root, folder))
    assert offered(load(folder), root)
    return root, folder


def test_a_proof_does_not_outlive_its_game_version(tmp_path: Path) -> None:
    root, folder = _proven(tmp_path)
    _ = (folder / "game.json").write_text(json.dumps({"version": "101.104.1"}), encoding="utf-8")

    assert offered(load(folder), root) == []


def test_a_proof_does_not_outlive_a_changed_delivery(tmp_path: Path) -> None:
    root, folder = _proven(tmp_path)
    things = folder / "things.json"
    table = cast("dict[str, list[int]]", json.loads(things.read_text(encoding="utf-8")))
    table["Shepherd"] = [*table["Shepherd"], 4]
    _ = things.write_text(json.dumps(table), encoding="utf-8")

    assert offered(load(folder), root) == []


def test_no_part_of_the_delivery_is_long() -> None:
    catalogue = load()
    every = [(key, version) for key, piece in catalogue.pieces.items() for version in piece.versions]
    deliverable = [each for each in every if isinstance(choose(catalogue, *each), Chosen)]
    text = script({1: of_versions(catalogue, deliverable)}, {1: (10, 10)})
    calls = ("xsEffectAmount(", "xsCreateUnit(")
    runs = [
        sum(1 for _ in lines)
        for is_call, lines in groupby(text.splitlines(), lambda s: s.strip().startswith(calls))
        if is_call
    ]

    assert max(runs) <= 100
