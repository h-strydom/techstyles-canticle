"""Finds the seed of the next roll before it is asked for, because checking a map takes up to a second.

Nothing of it is shown or saved before the player rolls, and the difficulty does not change what a seed gives.
"""

import secrets
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from typing import final

from crucible.maps.make import NoMapError, make
from crucible.melee import field_map
from crucible.melee.model import Setup
from crucible.melee.pool import Pool
from crucible.melee.prices import Prices
from crucible.melee.roll import roll

Draw = Callable[[], int]


def draw_seed() -> int:
    """Draw a seed for a roll."""
    return secrets.randbelow(10**9 - 1) + 1


@final
class Ahead:
    """Keeps one checked seed ready."""

    def __init__(self, pool: Pool, prices: Prices, draw: Draw = draw_seed) -> None:
        self._pool, self._prices, self._draw = pool, prices, draw
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="roll")
        self._ready: tuple[int, Future[int]] | None = None

    def _find(self, potential: int) -> int:
        while True:  # every map is checked before it is offered, and nearly every seed passes
            seed = self._draw()
            found = roll(self._pool, self._prices, Setup(seed, "moderate", potential))
            try:
                _ = make(field_map.spec(found))
            except NoMapError:
                continue
            return seed

    def prepare(self, potential: int) -> None:
        """Start to look for the next seed, unless one for this Potential is under way."""
        if self._ready is None or self._ready[0] != potential:
            self._ready = potential, self._worker.submit(self._find, potential)

    def take(self, potential: int) -> int:
        """Give a seed whose map passed, and start on the one after it.

        Raises:
            NothingToOfferError: the pool has nobody to play against.
        """
        self.prepare(potential)
        assert self._ready is not None  # prepare has just set it
        _, found = self._ready
        self._ready = None
        seed = found.result()
        self.prepare(potential)
        return seed
