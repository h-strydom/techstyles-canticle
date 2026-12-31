"""What a kind of map is made of. An archetype is only data; `make` reads it."""

from dataclasses import dataclass

from crucible.maps.dials import Dial


@dataclass(frozen=True)
class Archetype:
    """The shape of one kind of map. A count "per player" is made once and turned for each, so it is fair."""

    name: str
    dials: tuple[Dial, ...]
    closed: bool = False  # forest everywhere, with a clearing for each player and ways between neighbours
    woodlines: int = 0  # forests of its own near each start
    forests: int = 0  # wild forests per player, further out
    hills: int = 0  # per player
    rim: bool = False  # forest along the edge of the map
    pit: float = 0  # radius of the round pit in the middle, as a part of the size of the map
    extra_piles: int = 0  # small piles of gold and of stone in the open, per player
    levels: bool = False  # amounts by level (`land/`), not by the old dials
    feature: str = ""  # "band" or "centre": what a level map has across it or in its middle
