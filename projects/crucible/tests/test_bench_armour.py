"""Armour and attack: the game reads -1 for a class that a unit lacks, and some units have less than nought."""

from bench_matches import content, planned

from crucible.bench.group import CONTROL
from crucible.bench.judge import PROVEN, WRONG, judge
from crucible.bench.plan import Line, Plan
from crucible.bench.result import read
from crucible.civs.load import load

ARMOUR = "burmese/elephant_armour:normal"  # Melee and pierce armour of elephants.


def _said(found: Plan, data: bytes) -> str:
    (verdict,) = judge(load(), found, read(data, found.mark))
    return verdict.what


def _data(found: Plan, *, given_to_all: bool) -> bytes:
    added = {
        (4 if e.damage_class == "melee" else 3): e.value or 0
        for e in load().piece("burmese/elephant_armour").versions["normal"]
    }
    below = found.lines[0].key

    def reading(line: Line, stage: int) -> float:
        base = -1.0 if line.key == below else 2.0
        undelivered = line.player == CONTROL or stage == 0 or (line.key == below and not given_to_all)
        return base if undelivered else base + added[line.key.damage_class]

    return content(found, reading)


def test_a_real_value_below_nought_is_measured_like_any_other() -> None:
    found = planned(load(), ARMOUR)

    assert _said(found, _data(found, given_to_all=True)) == PROVEN


def test_a_real_value_below_nought_that_did_not_change_is_wrong() -> None:
    found = planned(load(), ARMOUR)

    assert _said(found, _data(found, given_to_all=False)) == WRONG
