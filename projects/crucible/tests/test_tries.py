"""A map is drawn without many tries: each try that the check turns down costs as much as the map itself.

Counted and not timed, so that a slow machine does not fail it.
"""

import pytest

from crucible.maps import make
from crucible.maps.land import draw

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
    drawn: list[list[str]] = []
    checked = draw.wrong

    def spy(found: draw.Drawn, *, has_woods: bool) -> list[str]:
        drawn.append(checked(found, has_woods=has_woods))
        return drawn[-1]

    monkeypatch.setattr(draw, "wrong", spy)
    _ = make.make(make.Spec(seed, kind, tuple(n * 2 // players for n in range(players)), dials))
    assert len(drawn) == 1, drawn
