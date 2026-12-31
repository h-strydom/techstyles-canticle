"""A Crucible run, as plain values."""

from dataclasses import dataclass, field

from crucible.melee.model import Chosen, Rolled
from crucible.mixing.model import Mixing
from crucible.record import Record


@dataclass(frozen=True)
class Card(Record):
    """One of the three after a win: a Boon, or a piece in a version that goes into the slot of `base`."""

    boon: Chosen | None = None
    piece: str = ""
    version: str = ""
    base: str = ""  # the own piece that leaves its slot; the same as `piece` for a better version of an own one


@dataclass(frozen=True)
class Run(Record):
    """All of one run. Its battles are rolled when it is opened, and `stage` of them are won."""

    seed: int
    boss: str
    battles: tuple[Rolled, ...]
    stage: int = 0
    started: bool = False  # from then on the difficulty and your civilization are fixed
    mark: int = 0  # of the load of the battle at `stage`; 0 while it was not taken into the game
    mixing: Mixing = field(default_factory=Mixing)  # your civilization as it stands in this run
    cards: tuple[Card, ...] = ()  # waiting to be picked from
    picks: tuple[Card, ...] = ()
    easiest: str = ""  # the lowest difficulty that a battle of this run was won on
    lost: int = 0
