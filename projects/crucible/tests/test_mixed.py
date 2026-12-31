"""All kinds with all dials mixed, for a fixed set of seeds: none is refused, and none takes many tries.

The larger set, with the times, is `python -m crucible.maps.soak`.
"""

import pytest
from tries import counted

from crucible.maps import make
from crucible.maps.archetypes import LAND
from crucible.maps.fitted import fitted
from crucible.maps.soak import mixed

SEEDS = range(8)
# Of the seeds that the command once found refused or slow.
FOUND = [("divide", 5), ("divide", 16), ("pit", 21), ("black-forest-2", 19)]


@pytest.mark.parametrize(("kind", "seed"), [(kind, seed) for kind in LAND for seed in SEEDS] + FOUND)
def test_a_mixed_map_is_drawn_in_few_tries(kind: str, seed: int, monkeypatch: pytest.MonkeyPatch) -> None:
    drawn = counted(monkeypatch)
    assert make.make(mixed(seed, kind))
    assert len(drawn) <= 2, drawn


@pytest.mark.parametrize("band", ["forest", "gold", "cliffs"])
@pytest.mark.parametrize("team", [1, 2, 3, 4])
def test_a_band_with_one_passage_and_sites_is_drawn_in_few_tries(
    band: str, team: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    drawn = counted(monkeypatch)
    dials = fitted("divide", {"band": band, "passages": "1", "sites": "both"}, (0, 1))
    assert make.make(make.Spec(3, "divide", (0,) * team + (1,) * team, dials))
    assert len(drawn) <= 2, drawn
