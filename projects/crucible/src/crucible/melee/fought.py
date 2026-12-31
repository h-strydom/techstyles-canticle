"""One battle as the save keeps it for good: what was played, how it ended, what it paid and what each player did.

`Save.battles` holds them, the oldest first, and nothing removes one. The History screen reads these and nothing else.
A number or a text that is missing or empty was not recorded, which does not say 0.
"""

from dataclasses import dataclass

from crucible.melee.model import Rolled
from crucible.melee.pay import Reward
from crucible.record import Record
from crucible.report import Tally


@dataclass(frozen=True)
class Swapped(Record):
    """A slot of your civilization that did not hold its own piece in Normal."""

    base: str  # the own piece, which names the slot
    piece: str
    version: str


@dataclass(frozen=True)
class Worn(Record):
    """An item that was on in a battle."""

    item: str
    rarity: str


@dataclass(frozen=True)
class Taken(Record):
    """What a battle had besides its roll, as it was taken into the game."""

    civ: str = ""  # yours
    swaps: tuple[Swapped, ...] = ()
    map: str = ""
    king_draws: int = 0  # more draws that a King that you kill pays; 0 without the bonus for it
    worn: tuple[Worn, ...] = ()
    lost: str = ""  # the Lost Art that was added


@dataclass(frozen=True)
class Fought(Record):
    """One battle that has its result."""

    rolled: Rolled  # enemies, ally, goal, curses, boons, and the difficulty and Potential that were played
    taken: Taken
    won: bool
    played: str = ""  # when the result was seen, in UTC as ISO 8601
    defeated: tuple[bool, ...] = ()  # for each enemy, whether he fell while you stood
    paid: tuple[Reward, ...] = ()
    report: int = 0  # the version of the report; 0 when the game told nothing
    length: int | None = None  # game seconds
    players: tuple[Tally, ...] = ()  # you, then your ally, then the enemies
    run: int = 0  # the seed of the Crucible run it was part of; 0 in the Grand Melee
    cleared: bool = False  # the win that finished that run
    easiest: str = ""  # with `cleared`: the lowest difficulty that any win of the run counts as
    played_on: str = ""  # of a run: what was chosen in the game, which All In does not pay by
