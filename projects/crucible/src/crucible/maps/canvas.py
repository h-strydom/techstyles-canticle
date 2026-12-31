"""The map while it is drawn: what is forest, water, taken, or kept free of forest."""

import random
from collections.abc import Iterable
from dataclasses import dataclass, field

from crucible.field import DECORATION, Kind, Thing
from crucible.maps.rim import Rim
from crucible.maps.seats import EDGE, Seat
from crucible.maps.shapes import Tile


class NoPlaceError(Exception):
    """Something found no room. The try is given up."""


@dataclass
class Canvas:
    """One try at a map."""

    random: random.Random
    size: int
    seats: tuple[Seat, ...]
    rim: Rim | None = None  # the forest at the edge of the map
    edge: int = EDGE  # tiles from the ring of starts to the edge of the map
    things: list[Thing] = field(default_factory=list[Thing])
    forest: set[Tile] = field(default_factory=set[Tile])
    water: set[Tile] = field(default_factory=set[Tile])
    taken: set[Tile] = field(default_factory=set[Tile])  # where an object is
    kept: set[Tile] = field(default_factory=set[Tile])  # where no forest and no pond may grow
    pit: set[Tile] = field(default_factory=set[Tile])
    ways: set[Tile] = field(default_factory=set[Tile])  # left open, to walk on
    flat: set[Tile] = field(default_factory=set[Tile])  # under buildings, where no hill rises

    def free_of_the_edge(self, tile: Tile) -> bool:
        """Say whether a tile is on the map, not on its outermost row and not in or close to the rim."""
        if not (1 <= tile[0] < self.size - 1 and 1 <= tile[1] < self.size - 1):
            return False
        return self.rim is None or not self.rim.covers(tile, margin=3)

    def free(self, tile: Tile) -> bool:
        """Say whether an object can be put here."""
        used = tile in self.taken or tile in self.forest or tile in self.water or tile in self.ways
        return not used and self.free_of_the_edge(tile)

    def free_for_water(self, tile: Tile) -> bool:
        """Say whether a pond can cover this tile. It may cut into a forest, but not into a way."""
        used = tile in self.taken or tile in self.kept or tile in self.water or tile in self.pit
        return not used and self.free_of_the_edge(tile)

    def flood(self, tiles: Iterable[Tile]) -> None:
        """Make water of these tiles, with a shore around them that stays open."""
        wet = set(tiles)
        shore = {(x + dx, y + dy) for x, y in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        self.water |= wet
        self.forest -= shore
        self.keep(shore, 0)

    def keep(self, tiles: Iterable[Tile], margin: int = 1) -> None:
        """Keep these tiles and those beside them free of forest and ponds."""
        steps = range(-margin, margin + 1)
        self.kept |= {(x + dx, y + dy) for x, y in tiles for dx in steps for dy in steps}

    def add(self, kind: Kind, x: float, y: float, player: int = 0, *, margin: int = 1) -> None:
        """Put an object on the map."""
        self.put(Thing(kind, x, y, player), margin=margin)

    def put(self, thing: Thing, *, margin: int = 1) -> None:
        """Put an object on the map that says itself which picture it shows."""
        kind = thing.kind
        self.things.append(thing)
        self.keep(thing.tiles(), margin)
        if kind not in DECORATION:  # animals too, so that nothing is put on them later
            self.taken |= set(thing.tiles())
