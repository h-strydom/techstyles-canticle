"""The map while it is drawn: what is forest, water, taken, or kept free of forest."""

import random
from collections.abc import Iterable
from dataclasses import dataclass, field

from crucible.field import DECORATION, Kind, Thing
from crucible.maps.seats import Seat
from crucible.maps.shapes import Tile


class NoPlaceError(Exception):
    """Something found no room. The try is given up."""


@dataclass
class Canvas:
    """One try at a map."""

    random: random.Random
    size: int
    seats: tuple[Seat, ...]
    edge: int = 1  # tiles at the border of the map that no object is put on
    things: list[Thing] = field(default_factory=list[Thing])
    forest: set[Tile] = field(default_factory=set[Tile])
    water: set[Tile] = field(default_factory=set[Tile])
    taken: set[Tile] = field(default_factory=set[Tile])  # where an object is
    kept: set[Tile] = field(default_factory=set[Tile])  # where no forest and no pond may grow

    def inside(self, tile: Tile) -> bool:
        """Say whether a tile is on the map, and not at its border."""
        return self.edge <= tile[0] < self.size - self.edge and self.edge <= tile[1] < self.size - self.edge

    def free(self, tile: Tile) -> bool:
        """Say whether an object can be put here."""
        return self.inside(tile) and not (tile in self.taken or tile in self.forest or tile in self.water)

    def keep(self, tiles: Iterable[Tile], margin: int = 1) -> None:
        """Keep these tiles and those beside them free of forest and ponds."""
        steps = range(-margin, margin + 1)
        self.kept |= {(x + dx, y + dy) for x, y in tiles for dx in steps for dy in steps}

    def add(self, kind: Kind, x: float, y: float, player: int = 0, *, margin: int = 1) -> None:
        """Put an object on the map."""
        thing = Thing(kind, x, y, player)
        self.things.append(thing)
        self.keep(thing.tiles(), margin)
        if kind not in DECORATION:  # animals too, so that nothing is put on them later
            self.taken |= set(thing.tiles())
