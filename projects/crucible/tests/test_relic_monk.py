"""The Monk with a Relic of an achievement: beside your first finished Monastery, and only there."""

from collections.abc import Callable
from operator import itemgetter
from typing import cast

import pytest
from test_report_numbers import told
from xs_report import Match, function_of

from crucible import relic_monk, variables

MONASTERY, MONK_WITH_RELIC = 104, 286
Place = tuple[float, float]
SIZE = 120


class Ground:
    """What the script of the Monk asks of the game, on a map where some tiles are taken."""

    def __init__(self) -> None:
        self.monasteries: dict[int, tuple[Place, float]] = {}  # by number: its middle and hit points
        self.taken: set[Place] = set()
        self.made: list[tuple[int, int, Place]] = []
        self.variables: dict[int, int] = {variables.RELIC: 0}
        self._found: list[int] = []
        space: dict[str, object] = {
            "xsTriggerVariable": self.variables.__getitem__,
            "xsSetTriggerVariable": self.variables.__setitem__,
            "xsGetPlayerUnitIds": self._ids,
            "xsArrayGetSize": self._size,
            "xsArrayGetInt": self._at,
            "xsGetUnitHitpoints": self._hitpoints,
            "xsGetUnitPosition": self._position,
            "xsVectorGetX": itemgetter(0),
            "xsVectorGetY": itemgetter(1),
            "xsVectorSet": self._vector,
            "xsCreateUnit": self._create,
            "crucibleMonkList": -1,
            "cMonkMap": float(SIZE),
            "true": True,
            "false": False,
        }
        for name in ("crucibleMonkAt", "crucibleMonkLook"):
            exec(function_of(relic_monk.SCRIPT, name, {"crucibleMonkList"}), space)
        self.look: Callable[[], None] = cast("Callable[[], None]", space["crucibleMonkLook"])

    def _size(self, _: int) -> int:
        return len(self._found)

    def _at(self, _: int, place: int) -> int:
        return self._found[place]

    def _hitpoints(self, unit: int) -> float:
        return self.monasteries[unit][1]

    def _position(self, unit: int) -> Place:
        return self.monasteries[unit][0]

    def _vector(self, x: float, y: float, _: float) -> Place:
        return (x, y)

    def _ids(self, player: int, kind: int, _: int) -> int:
        self._found = list(self.monasteries) if (player, kind) == (1, MONASTERY) else []
        return 0

    def _create(self, kind: int, player: int, at: Place, _f: bool, _s: bool, check: bool) -> int:
        if check and at in self.taken:
            return -1
        self.made.append((kind, player, at))
        return len(self.made)


def finished(ground: Ground, unit: int = 7, at: Place = (40.5, 50.5)) -> None:
    """Let a Monastery stand, as the trigger of the battle would see it."""
    ground.monasteries[unit] = (at, 2100.0)
    if ground.variables[variables.RELIC] == 0:  # the trigger runs once in a match
        ground.variables[variables.RELIC] = 1


def shares_a_side(tile: Place, middle: Place) -> bool:
    """Say whether a tile touches a Monastery of 3 by 3 tiles with a whole side."""
    near, far = sorted((abs(tile[0] - middle[0]), abs(tile[1] - middle[1])))
    return far == 2 and near <= 1


def test_nothing_comes_before_a_monastery_is_finished() -> None:
    ground = Ground()
    ground.monasteries[7] = ((40.5, 50.5), 1.0)
    ground.look()
    assert not ground.made


def test_the_monk_stands_on_a_free_tile_that_shares_a_side_with_it() -> None:
    ground = Ground()
    ground.taken = {(x + 0.5, y + 0.5) for x in range(60) for y in range(70) if (x, y) != (42, 51)}
    finished(ground)
    ground.look()
    ((kind, player, at),) = ground.made
    assert (kind, player) == (MONK_WITH_RELIC, 1)
    assert at == (42.5, 51.5)
    assert shares_a_side(at, (40.5, 50.5))


def test_the_finished_one_gets_him_not_the_foundation() -> None:
    ground = Ground()
    ground.monasteries[3] = ((10.5, 10.5), 4.0)
    finished(ground)
    ground.look()
    assert shares_a_side(ground.made[0][2], (40.5, 50.5))


def test_a_second_monastery_gets_none_and_neither_does_one_built_again() -> None:
    ground = Ground()
    finished(ground)
    ground.look()
    finished(ground, 8, (20.5, 20.5))
    ground.look()
    ground.monasteries.clear()
    ground.look()
    finished(ground, 9)
    ground.look()
    assert len(ground.made) == 1


def test_where_every_tile_is_taken_he_comes_as_soon_as_one_is_free() -> None:
    ground = Ground()
    ground.taken = {(x + 0.5, y + 0.5) for x in range(60) for y in range(70)}
    finished(ground)
    ground.look()
    assert not ground.made
    ground.taken.clear()
    ground.look()
    assert len(ground.made) == 1


def test_his_relic_is_on_the_map_from_the_moment_he_comes() -> None:
    match = Match((1, 2))
    match.holds(100)
    match.counts[0, 285] = 4
    match.variables[variables.RELIC] = 1
    match.second(1)
    assert told(match).players[0].numbers["relics_on_map"] == 4
    match.variables[variables.RELIC] = 2
    match.second(600)
    assert told(match).players[0].numbers["relics_on_map"] == 5


@pytest.mark.parametrize("middle", [(1.5, 1.5), (118.5, 118.5)], ids=["the first corner", "the last corner"])
def test_no_monk_is_put_outside_the_map(middle: Place) -> None:
    ground = Ground()
    finished(ground, at=middle)
    across = (-1.0, 0.0, 1.0)
    x, y = middle
    beside = [
        *((x + i, y + side) for i in across for side in (-2.0, 2.0)),
        *((x + s, y + i) for i in across for s in (-2.0, 2.0)),
    ]
    ground.taken = {(a, b) for a, b in beside if 0 < a < SIZE and 0 < b < SIZE}
    ground.look()
    assert ground.made == []  # every tile inside the map is taken
