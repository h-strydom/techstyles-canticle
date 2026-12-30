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
class Match:
    """The battle that was taken into the game, and how it ended. `watch`: one is out and has no result yet."""

    state: MatchState
    sample: bool
    title: str = ""
    lines: tuple[str, ...] = ()
    paid: tuple[Paid, ...] = ()
    wins: Wins | None = None
    watch: bool = False


Kind = Literal["uu", "ut", "bonus", "team"]
Level = Literal["normal", "improved", "perfect"]


@dataclass(frozen=True)
class Raise:
    """The next version of the piece in a place. `lock` says what stops it, or nothing."""

    level: Level
    text: str
    shards: int
    lock: str


@dataclass(frozen=True)
class Place:
    """One place of your civilization and what is in it: `civ` is whose piece it is.

    A fixed one keeps its own; a shut one is not open to swaps yet. `name` is empty for a bonus, and `text` says of
    a unique unit its class. `tiers` are the versions that it comes in, none for a unit. `age` is that of a unique
    technology, or empty.
    """

    key: str
    kind: Kind
    label: str
    name: str
    text: str
    tag: str
    tag_name: str
    civ: str
    art: str
    picture: str
    swapped: bool
    fixed: bool
    shut: bool
    level: Level
    tiers: tuple[Level, ...]
    age: str
    next: Raise | None


@dataclass(frozen=True)
class CivCard:
    """A civilization in the grid, and its own pieces in words. `changed`: your version of it differs."""

    name: str
    art: str
    owned: bool
    changed: bool
    bonuses: tuple[str, ...]
    units: str
    techs: str
    team: str


@dataclass(frozen=True)
class YourCivs:
    """All that Your Civs shows: the civilization that is chosen, changed in place."""

    sample: bool
    notice: str
    civ: str
    art: str
    civs: tuple[CivCard, ...]
    changes: tuple[str, ...]
    used: int
    limit: int
    crowns: int
    shards: int
    any_age: bool
    places: tuple[Place, ...]
    lost_art: str


@dataclass(frozen=True)
class Option:
    """A piece that could go into a place. `own`: your civilization's own; `lock`: why it cannot go in now."""

    key: str
    civ: str
    name: str
    text: str
    tag: str
    tag_name: str
    picture: str
    own: bool
    current: bool
    lock: str


@dataclass(frozen=True)
class Options:
    """The pieces of every civilization that are of a place's kind, your own first."""

    options: tuple[Option, ...]
