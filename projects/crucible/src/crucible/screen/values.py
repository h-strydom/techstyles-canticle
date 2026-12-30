"""What passes to the screen, as plain values. The types of the screen are made from these (`typescript.py`).

A screen shows these as they are: every word about the game is chosen here, and no figure of a battle that is not
yet won is among them.
"""

from dataclasses import dataclass
from typing import Literal

Much = Literal["", "a little", "plainly", "a lot"]
RewardKind = Literal["glory", "shard", "crown", "item"]
# "refused" cannot be played yet; "void" ended without a result; "none" means that no battle is out.
MatchState = Literal["none", "refused", "waiting", "playing", "won", "lost", "void"]
Pretended = Literal["won", "lost", "gave up", "no result"]


@dataclass(frozen=True)
class Modifier:
    """A Global, Boon or Curse on the screen. `much` says how far it moves the reward, in the direction of `lowers`."""

    name: str
    text: str
    much: Much
    lowers: bool


@dataclass(frozen=True)
class Seat:
    """One computer player at the table."""

    civ: str
    art: str
    ally: bool
    curses: tuple[Modifier, ...]


@dataclass(frozen=True)
class Goal:
    """What wins the battle."""

    name: str
    text: str
    art: str


@dataclass(frozen=True)
class Reward:
    """The estimate before a battle. `share` fills the bars, from 0 to 1."""

    share: float
    raised: str
    lowered: str
    about: tuple[str, ...]
    kinds: tuple[RewardKind, ...]
    loss: str


@dataclass(frozen=True)
class Board:
    """The rolled battle."""

    number: int
    map: str
    map_art: str
    dials: tuple[str, ...]
    goal: Goal
    side: str
    globals: tuple[Modifier, ...]
    boons: tuple[Modifier, ...]
    seats: tuple[Seat, ...]
    reward: Reward


@dataclass(frozen=True)
class Wins:
    """The wins toward the next Crucible run, and the runs that wait."""

    count: int
    of: int
    words: str
    tip: str
    runs: int


@dataclass(frozen=True)
class Own:
    """Your civilization as it goes into the battle."""

    name: str
    art: str
    items: str
    pieces: str


@dataclass(frozen=True)
class Screen:
    """All that the Grand Melee shows. Without a board, `empty` says why."""

    sample: bool
    notice: str
    difficulties: tuple[str, ...]
    difficulty: int
    wins: Wins
    own: Own
    board: Board | None
    empty: str
    can_bring_back: bool


@dataclass(frozen=True)
class Paid:
    """So much of one thing, after a battle. `of` names the civilization of shards."""

    kind: RewardKind
    amount: int
    of: str


@dataclass(frozen=True)
class SaveLine:
    """One save on the home page. With a `problem` it can only be deleted. `parting` is asked before that."""

    id: str
    name: str
    civ: str
    art: str
    about: str
    glory: int
    shards: int
    crowns: int
    problem: str
    parting: str


@dataclass(frozen=True)
class Home:
    """The saves, the last played first. `last` is the one that Continue opens.

    `opened`: the call opened a save. `added`: it added one. `said` is told to the player once.
    """

    sample: bool
    saves: tuple[SaveLine, ...]
    last: str
    opened: bool
    added: bool
    said: str


@dataclass(frozen=True)
class Export:
    """A save as a text, or nothing and why."""

    text: str
    said: str


@dataclass(frozen=True)
class Topic:
    """Some short lines under one heading."""

    title: str
    lines: tuple[str, ...]


@dataclass(frozen=True)
class CivCard:
    """A civilization that a new game can be started with."""

    name: str
    art: str
    about: str
    topics: tuple[Topic, ...]


@dataclass(frozen=True)
class Choice:
    """All of them, and the one that is picked when the screen opens."""

    civs: tuple[CivCard, ...]
    first: str


@dataclass(frozen=True)
class Match:
    """The battle that was taken into the game, and how it ended. `watch`: one is out and has no result yet."""

    state: MatchState
    sample: bool
    title: str = ""
    lines: tuple[str, ...] = ()
    paid: tuple[Paid, ...] = ()
    wins: Wins | None = None
    watch: bool = False


@dataclass(frozen=True)
class Offer:
    """A civilization in the Store. `own` and `regional` are Shards, and `toward` is how much of the price they are."""

    card: CivCard
    region: str
    owned: bool
    own: int
    regional: int
    toward: int
    ready: bool  # it can be unlocked now


@dataclass(frozen=True)
class Shop:
    """The page Civilisations of the Store. `first` is picked when it opens, and `said` is told once."""

    offers: tuple[Offer, ...]
    cost: int
    owned: int
    first: str
    said: str
