"""The circles over what an opponent cannot reach on foot, on a made-up map with a strait."""

import tracemalloc

from ror_missions.originals import Object, Original, Player
from ror_missions.shores import cut_off

SIZE, GRASS, WATER = 80, 0, 1
TOWN_CENTER, VILLAGER = 109, 83


def _player(number: int, thing: Object) -> Player:
    return Player(
        number=number,
        name="",
        human=number == 1,
        civilization=0,
        age="Stone Age",
        food=0,
        wood=0,
        gold=0,
        stone=0,
        population=50,
        switched_off=(),
        switched_off_unknown=(),
        stances=(),
        objects=(thing,),
        conditions=(),
        wins_with_allies=False,
    )


def test_the_circles_across_a_strait_take_little_memory() -> None:
    """A set of tiles for each circle took gigabytes on the largest maps, and the check ran out of memory."""
    row = bytes([GRASS] * 38 + [WATER] * 4 + [GRASS] * 38)
    person = _player(1, Object(1, TOWN_CENTER, 60.5, 40.5))
    other = _player(2, Object(2, VILLAGER, 10.5, 40.5))
    strait = Original(SIZE, SIZE, row * SIZE, bytes(SIZE * SIZE), {}, (person, other), ())
    tracemalloc.start()
    try:
        circles = cut_off(strait, other)
        _, most = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert any((60 - x) ** 2 + (40 - y) ** 2 < far**2 for x, y, far in circles)
    assert all((37 - x) ** 2 >= far**2 for x, _, far in circles)  # None reaches his own side.
    assert most < 10 * 1024**2
