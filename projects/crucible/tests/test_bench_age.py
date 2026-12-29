"""Another civilization's unique technology is not there before the age on its card."""

import pytest
from bench_matches import content, given, planned

from crucible.bench.group import CONTROL
from crucible.bench.judge import PROVEN, WRONG, judge
from crucible.bench.measures import HEALED
from crucible.bench.plan import Line
from crucible.bench.result import read
from crucible.civs.load import load
from crucible.civs.model import AGES
from crucible.give.commands import Change
from crucible.give.versions import of_versions

CHIVALRY = "franks/chivalry"  # Work rate of the Stable times 1.4, a technology of the Imperial Age.


def test_a_unique_technology_is_given_at_its_age() -> None:
    catalogue = load()

    found = of_versions(catalogue, [(CHIVALRY, "normal")])

    assert found
    assert all(isinstance(c, Change) and c.age == AGES.index(catalogue.piece(CHIVALRY).age) for c in found)


@pytest.mark.parametrize(("from_stage", "verdict"), [(1, WRONG), (4, PROVEN)])
def test_the_bench_reads_that_it_is_not_there_before(from_stage: int, verdict: str) -> None:
    found = planned(load(), f"{CHIVALRY}:normal")
    data = content(found, given(lambda rate: rate * 1.4, from_stage=from_stage))

    (said,) = judge(load(), found, read(data, found.mark))

    assert said.what == verdict


@pytest.mark.parametrize(("from_stage", "verdict"), [(1, WRONG), (3, PROVEN)])
def test_healing_that_comes_with_an_age_is_read_and_not_there_before(from_stage: int, verdict: str) -> None:
    catalogue = load()
    found = planned(catalogue, "dravidians/medical_corps:normal")  # Elephants heal, from the Castle Age.

    def reading(line: Line, stage: int) -> float:
        nothing = 1.0 if line.key.kind == HEALED else 0.0
        return nothing + 30 if line.player != CONTROL and stage >= from_stage else nothing

    (said,) = judge(catalogue, found, read(content(found, reading), found.mark))

    assert said.what == verdict
