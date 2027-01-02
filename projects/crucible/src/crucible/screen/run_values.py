"""What passes to the page of a Crucible run, as plain values. The types of the screen are made from these.

Every word about the game is chosen here, and no figure of a battle that is not yet won is among them.
"""

from dataclasses import dataclass

from crucible.screen.values import MapSign


@dataclass(frozen=True)
class RunSign:
    """A picture and its name."""

    name: str
    art: str


@dataclass(frozen=True)
class RunModifier:
    """A rule or a curse, and what it does."""

    name: str
    text: str
    everyone: bool  # for you too, or a curse on the enemies


@dataclass(frozen=True)
class RunBattle:
    """One column: a battle as it can be seen before it is played. `boss` is named on the last one only."""

    numeral: str
    map: str
    map_art: str
    goal: str
    goal_text: str
    signs: tuple[MapSign, ...]
    enemies: tuple[RunSign, ...]
    curses: tuple[RunModifier, ...]
    boss: str
    won: bool


@dataclass(frozen=True)
class RunBoon:
    """A boon, in the hand or to be picked. A wild one has a title and takes something for what it gives."""

    name: str
    gives: str
    costs: str
    wild: bool
    art: str


@dataclass(frozen=True)
class RunTheme:
    """What holds for the whole run."""

    name: str
    art: str
    says: str
    always: tuple[RunModifier, ...]
    answers: tuple[str, ...]


@dataclass(frozen=True)
class RunChoice:
    """One thing that a Crown upgrade of a run can be used on."""

    id: str
    text: str


@dataclass(frozen=True)
class RunCrown:
    """A Crown upgrade that can be used on the run now, `left` times, and on what."""

    id: str
    name: str
    left: int
    choices: tuple[RunChoice, ...]


@dataclass(frozen=True)
class RunPage:
    """The whole page. Without a theme there is no run. `said` is what the player is to be told."""

    sample: bool
    said: str
    theme: RunTheme | None
    battles: tuple[RunBattle, ...]
    stage: int
    civ: str
    civ_art: str
    difficulties: tuple[str, ...]
    difficulty: int
    fixed: bool  # whether the difficulty can no longer be set
    held: tuple[RunBoon, ...]
    slots: tuple[str, ...]  # the picks that are still to come
    offer: tuple[RunBoon, ...]
    offer_title: str
    offer_note: str
    offer_number: int  # a pick names it, so that one for an earlier offer is refused
    note: str
    action: str
    prizes: int  # items of which one is to be picked
    brings_item: bool  # whether the end of a run can still bring one
    crown: tuple[RunCrown, ...] = ()
