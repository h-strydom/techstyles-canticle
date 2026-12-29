"""Another civilization's unique technology is not there before the age on its card."""

import pytest
from bench_matches import content, given, planned

from crucible.bench.judge import PROVEN, WRONG, judge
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
