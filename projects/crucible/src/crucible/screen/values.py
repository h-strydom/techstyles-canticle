"""What passes to the screen, as plain values. The types of the screen are made from these (`typescript.py`).

A screen shows these as they are: every word about the game is chosen here, and no figure of a battle that is not
yet won is among them.
"""

from dataclasses import dataclass
from typing import Literal

RewardKind = Literal["glory", "shard", "crown", "item"]
# "refused" cannot be played yet; "void" ended without a result; "none" means that no battle is out.
MatchState = Literal["none", "refused", "waiting", "playing", "won", "lost", "void", "owed"]
Pretended = Literal["won", "lost", "gave up", "no result"]


@dataclass(frozen=True)
class Modifier:
    """A Global, Boon or Curse on the screen. `medal`: its step, 1 bronze, 2 silver and 3 gold, or 0 for none."""

    name: str
    text: str
    medal: int = 0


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
    line: str  # the goal, who stands against whom, and what the battle pays: "Conquest: 1v3, 160%"


@dataclass(frozen=True)
class Share:
    """One kind that a fallen enemy can pay, and how often it does next to the others."""

    kind: RewardKind
    name: str
    weight: int
    tip: str  # what else there is to know about it, or nothing


@dataclass(frozen=True)
class Reward:
    """What a battle can pay, without any amount. `odds` says the bar in words."""

    title: str
    shares: tuple[Share, ...]
    odds: str
    win: str


MapRow = Literal["resources", "map", "start"]
Arrow = Literal["", "up", "down"]


@dataclass(frozen=True)
class MapSign:
    """An icon of the map card. `arrow`: more or less than usual, or nothing. `words` are said on hover.

    `medal`: how many fish a pond has, 1 bronze, 2 silver and 3 gold, or 0 for none.

    The signs come in their order. Those of one `row` follow each other, and each row starts a new line.
    """

    art: str
    words: str
    arrow: Arrow
    row: MapRow
    medal: int = 0


@dataclass(frozen=True)
class Board:
    """The rolled battle."""

    number: int
    map: str
    map_art: str
    signs: tuple[MapSign, ...]
    goal: Goal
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
    crucible: bool  # whether the menu has The Crucible: from the time that the first run opened


@dataclass(frozen=True)
class Own:
    """Your civilization as it goes into the battle."""

    name: str
    art: str
    unit: str  # the unique unit that your Castle trains, or nothing
    items: str  # the items that are on, or nothing
    pieces: str
    change: bool  # there is another civilization to play
    lock: str  # why it cannot be changed now, or nothing


@dataclass(frozen=True)
class Entry:
    """An entry that the save has in its menus. `new`: it was not opened yet. `waiting`: how much is to claim there."""

    id: str
    new: bool
    waiting: int = 0


@dataclass(frozen=True)
class Levels:
    """The Potential and the Chaos that are chosen, the highest of each that is open, and what opens more."""

    potential: int
    potential_max: int
    potential_tip: str
    chaos: int
    chaos_max: int
    chaos_tip: str


@dataclass(frozen=True)
class Screen:
    """All that the Grand Melee shows. Without a board, `empty` says why."""

    sample: bool
    notice: str
    difficulties: tuple[str, ...]
    difficulty: int
    wins: Wins | None  # nothing while the runs have no page
    own: Own
    levels: Levels
    recalculate: bool  # whether to ask for it: this version is new to the save, and nothing is out
    board: Board | None
    empty: str
    can_bring_back: bool
    menu: tuple[Entry, ...]
    fought: int  # the finished battles that there are to look back on


@dataclass(frozen=True)
class Paid:
    """So much of one thing, after a battle. `name` is what stands behind the amount; an item has a name only."""

    kind: RewardKind
    amount: int
    name: str


@dataclass(frozen=True)
class Fallen:
    """An enemy who fell, and what he paid."""

    civ: str
    art: str
    paid: Paid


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
    fallen: tuple[Fallen, ...] = ()
    paid: tuple[Paid, ...] = ()  # on top, for the win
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
class Owned:
    """A version that you have of the piece in a place. `lock` says why it cannot stand there now, or nothing."""

    level: Level
    lock: str
    cost: int  # of the room, what the place would take at this version


@dataclass(frozen=True)
class Place:
    """One place of your civilization and what is in it: `civ` is whose piece it is.

    A fixed one keeps its own; a shut one is not open to swaps yet. `name` is empty for a bonus, and `text` says of
    a unique unit its class. `tiers` are the versions that it comes in, none for a unit. `age` is that of a unique
    technology, or empty. `owned` are the versions to choose from, none while you have only Normal.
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
    owned: tuple[Owned, ...]
    added: bool  # beside the own ones, as Second Guard and Team Bonus allow it
    double: str  # what the button for Twice Blessed says, or nothing where there is none
    double_lock: str
    cost: int  # what it takes of the room now; a piece in its own civilization takes nothing


@dataclass(frozen=True)
class YourCiv:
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
class LostArt:
    """The Lost Art of a civilization. `why` says why none can be picked, or nothing."""

    why: str
    picked: str
    choices: tuple[str, ...]


@dataclass(frozen=True)
class YourCivs:
    """All that Your Civs shows: the civilization that is chosen, changed in place."""

    sample: bool
    notice: str
    civ: str
    art: str
    civs: tuple[YourCiv, ...]
    changes: tuple[str, ...]
    used: int  # complexity that the civilization's places take
    room: int  # what it can take
    crowns: int
    shards: int
    any_age: bool
    places: tuple[Place, ...]
    lost_art: LostArt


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
    cost: int  # of the room, what the place would take with it


@dataclass(frozen=True)
class Options:
    """The pieces of every civilization that are of a place's kind, your own first."""

    options: tuple[Option, ...]


@dataclass(frozen=True)
class Upgrade:
    """An upgrade of the Glory Store. `max` is 0 for one without an end, `price` 0 when there is nothing to buy.

    `every` holds the value of every level, or for one without an end what each further level adds. `mastery` is
    empty when there is none to have. `spelled` names what is in each group that the words of the upgrade shorten.

    `now` is empty before the first level, and `after` at the highest. `action` is what the button says, and `lock`
    why it cannot be pressed, or nothing.
    """

    id: str
    name: str
    art: str
    level: int
    max: int
    now: str
    after: str
    price: int
    action: str
    lock: str
    mastery: str
    mastery_text: str
    every: str
    spelled: tuple[str, ...]


@dataclass(frozen=True)
class Glory:
    """The page Glory Store. `said` is told to the player once."""

    upgrades: tuple[Upgrade, ...]
    glory: int
    said: str


@dataclass(frozen=True)
class CrownUpgrade:
    """An upgrade of the Crown Shop. `every` says what each level gives, `now` is empty before the first and
    `after` at the highest. `refund` is the Glory that it would pay back now, or 0.
    """

    id: str
    tab: str
    name: str
    art: str
    level: int
    max: int
    now: str
    after: str
    price: int
    action: str
    lock: str
    every: tuple[str, ...]
    refund: int
    note: str = ""  # when what was bought holds, where that is not at once


@dataclass(frozen=True)
class CrownShop:
    """The page Crown Shop. A tab is its name and, as its one line, its id."""

    tabs: tuple[Topic, ...]
    upgrades: tuple[CrownUpgrade, ...]
    crowns: int
    said: str


@dataclass(frozen=True)
class Mark:
    """An enemy of a battle of the past. One who stood is grey."""

    name: str
    art: str
    down: bool


@dataclass(frozen=True)
class Past:
    """One row of History. `about` holds only what was recorded."""

    art: str  # of the map, or nothing
    name: str
    won: bool
    about: str
    marks: tuple[Mark, ...]
    glory: int
    shards: int
    items: str  # what else it paid, or nothing


@dataclass(frozen=True)
class Figure:
    """One number of the statistics. Without a `value` the game did not give it, and none is shown."""

    name: str
    value: str
    note: str
    art: str = ""  # of a civilization


@dataclass(frozen=True)
class Group:
    """A row of figures under one heading."""

    title: str
    figures: tuple[Figure, ...]


@dataclass(frozen=True)
class History:
    """The battles of this save, the latest first, and what they add up to."""

    won: str
    kept: str  # how many battles kept their numbers, or nothing when all did
    battles: tuple[Past, ...]
    statistics: tuple[Group, ...]


@dataclass(frozen=True)
class ItemCard:
    """One item on its page. Without a `rarity` it was not found, and `main` says what it can give."""

    id: str
    name: str
    group: str  # the tab: "army", "realm" or "unique"
    rarity: str
    word: str
    type: str
    main: str
    costs: str  # what it takes in return, or nothing
    lines: tuple[str, ...]
    next: str  # what improving gives, or nothing where it cannot be improved
    price: int
    affordable: bool
    wearable: bool  # it is owned, and the game can be given it
    worn: bool


@dataclass(frozen=True)
class ItemTab:
    """A tab of the items, there once something in it was found."""

    id: str
    name: str


@dataclass(frozen=True)
class ItemsPage:
    """All that the page Items shows. `slots` holds the id of each item that is on, or nothing for a free slot."""

    tabs: tuple[ItemTab, ...]
    cards: tuple[ItemCard, ...]
    slots: tuple[str, ...]


@dataclass(frozen=True)
class FeatCard:
    """One feat. `have` of `need` toward the next step, `reached` of `levels` steps done. `pays` is 0 after the last.

    `due`: a step is reached, and its reward of `pays` waits to be claimed. `text` and `need` are then of that step.
    """

    id: str
    name: str
    art: str
    text: str
    have: int
    need: int
    reached: int
    levels: int
    sign: RewardKind
    pays: int
    due: bool


@dataclass(frozen=True)
class GoalCard:
    """One achievement. `tier` goes from 0, easy, to 3, extreme. `due`: met, and waits to be accepted."""

    id: str
    name: str
    art: str
    tier: int
    text: str
    buff: str
    done: bool
    due: bool


@dataclass(frozen=True)
class FeatsPage:
    """The feats of the open save, those of the civilisations, and the achievements that it can work on."""

    feats: tuple[FeatCard, ...]
    civs: tuple[FeatCard, ...]
    achievements: tuple[GoalCard, ...]
