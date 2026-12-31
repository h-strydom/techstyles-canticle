"""A map is drawn without many tries: each try that the check turns down costs as much as the map itself.

Counted and not timed, so that a slow machine does not fail it.
"""

import pytest
from tries import counted

from crucible.maps import make

SLOW = [
    (3, "divide", 6, {"band": "forest"}),
    (1, "divide", 6, {"band": "forest"}),
    (1, "divide", 8, {"band": "forest"}),
    (2, "divide", 8, {"band": "forest"}),
    (2, "divide", 8, {"band": "stone"}),
    (3, "pit", 8, {"centre": "wood"}),
    (2, "pit", 8, {"centre": "wood"}),
    (501, "arabia-2", 5, {"start": "stone"}),
    (947, "arabia-2", 6, {"start": "stone"}),
]


@pytest.mark.parametrize(("seed", "kind", "players", "dials"), SLOW)
def test_the_first_map_that_is_drawn_to_the_end_is_offered(
    seed: int, kind: str, players: int, dials: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    drawn = counted(monkeypatch)
    _ = make.make(make.Spec(seed, kind, tuple(n * 2 // players for n in range(players)), dials))
    assert len(drawn) == 1, drawn
