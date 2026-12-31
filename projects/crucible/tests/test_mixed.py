"""All kinds with all dials mixed, for a fixed set of seeds: none is refused, and none takes many tries.

The larger set, with the times, is `python -m crucible.maps.soak`.
"""

import pytest

from crucible.maps import make
from crucible.maps.archetypes import LAND
from crucible.maps.land import draw
from crucible.maps.soak import mixed

SEEDS = range(8)
# Of the seeds that the command once found refused or slow.
FOUND = [("divide", 5), ("divide", 16), ("pit", 21), ("black-forest-2", 19)]


@pytest.mark.parametrize(("kind", "seed"), [(kind, seed) for kind in LAND for seed in SEEDS] + FOUND)
def test_a_mixed_map_is_drawn_in_few_tries(kind: str, seed: int, monkeypatch: pytest.MonkeyPatch) -> None:
    checked = draw.wrong
    drawn: list[list[str]] = []

    def spy(found: draw.Drawn, *, has_woods: bool) -> list[str]:
        drawn.append(checked(found, has_woods=has_woods))
        return drawn[-1]

    monkeypatch.setattr(draw, "wrong", spy)
    assert make.make(mixed(seed, kind))
    assert len(drawn) <= 2, drawn
