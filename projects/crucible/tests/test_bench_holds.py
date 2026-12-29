"""What must not count: an unreadable class, a price after the game's rounding, and a proof that has gone stale."""

import json
from itertools import groupby
from pathlib import Path
from typing import cast

import pytest
from bench_matches import content, given, planned, repository

from crucible.bench.group import CONTROL, Chosen, choose
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG, judge
from crucible.bench.plan import Line, Plan
from crucible.bench.record import Places, record
from crucible.bench.result import read
from crucible.civs.load import load
from crucible.civs.offer import offered
from crucible.give.script import script
from crucible.give.versions import of_versions

TUSKS = "khmer/tusk_swords:improved"  # Attack of elephants. Those that shoot have no melee attack.
CASTLES = "franks/cheap_castles:normal"
SHEPHERDS = "britons/shepherds:normal"


def _said(found: Plan, data: bytes) -> str:
    (verdict,) = judge(load(), found, read(data, found.mark))
    return verdict.what


@pytest.mark.parametrize(
    ("control", "got", "verdict"),
    [(-1.0, -1.0, PROVEN), (-1.0, 4.0, WRONG), (0.0, 0.0, NOT_MEASURABLE)],
    ids=["left alone", "given what it lacks", "the data is not what the game has"],
)
def test_a_unit_without_the_class_is_expected_to_stay_without_it(control: float, got: float, verdict: str) -> None:
    found = planned(load(), TUSKS)
    lacks = load().lacks["9:4"]

    def reading(line: Line, stage: int) -> float:
        given_now = line.player != CONTROL and stage >= 3  # A unique technology comes in the Castle Age.
        if line.key.number in lacks:
            return got if given_now else control
        return 10.0 + (load().piece("khmer/tusk_swords").versions["improved"][0].value or 0) * given_now

    assert _said(found, content(found, reading)) == verdict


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
