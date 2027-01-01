"""A rolled battle of the Grand Melee, as plain values."""

from dataclasses import dataclass
from enum import Enum

from crucible.goals import CONQUER
from crucible.record import Record


class Side(Enum):
    """Who fights with whom."""

    APART = "apart"  # everyone against everyone
    ALLY = "ally"  # you and an ally against the others
    ALONE = "alone"  # you against all others, who hold together


class Kind(Enum):
    """The three kinds of modifier."""

    GLOBAL = "global"  # for everyone
    BOON = "boon"  # for you
    CURSE = "curse"  # for one enemy


@dataclass(frozen=True)
class Chosen(Record):
    """A modifier as it was rolled. It keeps its points, so that the pay is the one of the estimate.

    Points of a Boon are help for you, points of a Curse make the battle harder. Those of a Global may do either:
    above 0 is harder, below 0 is easier.
    """

    id: str
    name: str
    level: int
    points: int


@dataclass(frozen=True)
class Enemy(Record):
    """One computer player against you, and what only it gets."""

    civ: str
    curses: tuple[Chosen, ...] = ()


@dataclass(frozen=True)
class Item(Record):
    """An item that was drawn: what it followed from, and which one it turned out to be.

    One from before there was a list of items has no `id`.
    """

    seed: int
    difficulty: str
    potential: int
    id: str = ""
    rarity: str = ""


@dataclass(frozen=True)
class Setup:
    """What a roll is made from: the seed, what the player chose, and the number of the battle."""

    seed: int
    difficulty: str
    potential: int = 0
    number: int = 0
    players: int = 0  # how many shall play, from 2 to 8; 0 leaves it to the roll
    chaos: int = 0


@dataclass(frozen=True)
class Rolled(Record):
    """One battle. `seed` is what the rest of it, such as the map, follows from; `number` tells it from all others."""

    number: int
    seed: int
    difficulty: str
    potential: int
    side: Side
    enemies: tuple[Enemy, ...]
    ally: str = ""  # the civilization of your ally, or none
    globals: tuple[Chosen, ...] = ()
    boons: tuple[Chosen, ...] = ()
    goal: str = CONQUER.id
    dials: tuple[tuple[str, str], ...] = ()  # of its map, where not left to the seed
    chaos: int = 0
    ally_gifts: tuple[Chosen, ...] = ()  # what only the ally gets: for an enemy they would be curses
