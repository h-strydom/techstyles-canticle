"""What a map has across it or in its middle, and what the rest of the map and the check have to know of it."""

from dataclasses import dataclass

from crucible.field import Kind
from crucible.maps.shapes import Tile


@dataclass(frozen=True)
class Feature:
    """The kind of resource that it holds, none for bare rock, and the tiles that it covers.

    `clear` are the tiles around it where no loose cliff is put.
    """

    kind: Kind | None = None
    zone: frozenset[Tile] = frozenset()
    clear: frozenset[Tile] = frozenset()
    short: int = 0  # trees that found no room in it, which grow elsewhere
    hills: frozenset[Tile] = frozenset()  # that rise above the land
    peak: frozenset[Tile] = frozenset()  # of a mountain, round, in the middle
    sand: frozenset[Tile] = frozenset()  # bare ground, which shows where the feature lies
