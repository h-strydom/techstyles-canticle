"""Mixed civilizations and what the player owns for them, as plain values."""

from collections.abc import Mapping
from dataclasses import dataclass, field

FIRST = "Britons"  # what everybody starts with who chose nothing else


@dataclass(frozen=True)
class Swap:
    """A piece that stands in the slot of one of the civilization's own pieces."""

    base: str  # the key of the own piece, which names the slot
    piece: str


@dataclass(frozen=True)
class Mix:
    """A civilization with pieces of others. `swaps` are in the order in which they were put in."""

    civ: str
    swaps: tuple[Swap, ...] = ()


@dataclass(frozen=True)
class Deal:
    """A card of the offer: a piece in the version that taking it gives."""

    piece: str
    version: str


@dataclass(frozen=True)
class Mixing:
    """All that the save keeps of mixing.

    Owned pieces count for every mix. The offer stays until a card is taken or it is rolled again, also after a
    restart, and `number` tells it from all others, so that it is paid for only once.
    """

    civ: str = FIRST  # the civilization that was chosen for this game, which it plays while nothing is mixed
    seed: int = 0
    mixes: tuple[Mix, ...] = ()
    current: int = 0
    owned: Mapping[str, str] = field(default_factory=dict[str, str])  # the best version of each piece
    offer: tuple[Deal, ...] = ()
    number: int = 0
    swaps_used: int = 0
    unlocked: tuple[str, ...] = ()  # the civilizations that he has besides `civ`
