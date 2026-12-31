"""A Crucible run, as plain values."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.melee.model import Chosen, Rolled
from crucible.mixing.model import Mixing
from crucible.record import Record


@dataclass(frozen=True)
class Run(Record):
    """All of one run. Its battles are rolled when it is opened, and `stage` of them are won."""

    seed: int
    theme: str  # of `data/themes.json`; its boss stands in the last battle
    battles: tuple[Rolled, ...]
    stage: int = 0
    started: bool = False  # from then on the difficulty and your civilization are fixed
    mark: int = 0  # of the load of the battle at `stage`; 0 while it was not taken into the game
    mixing: Mixing = field(default_factory=Mixing)  # your civilization as it stands in this run
    cards: tuple[Chosen, ...] = ()  # the boons that wait to be picked from
    picks: tuple[Chosen, ...] = ()
    easiest: str = ""  # the lowest difficulty that a battle of this run was won on
    lost: int = 0
    upgrades: Mapping[str, int] = field(default_factory=dict[str, int])  # their levels when it was opened
    worn: tuple[tuple[str, str], ...] = ()  # the items and their rarities, fixed when it was started
    swaps: int = 0  # maps that were swapped, as rethemes, struck and banned count what was used
    rethemes: int = 0
    struck: tuple[str, ...] = ()  # curses
    banned: tuple[str, ...] = ()  # boons
    all_in: int = 0  # the number of the one battle that pays double, 0, or -1 once lost
    more: int = 0  # picks that still follow the one that waits
    gone: tuple[str, ...] = ()  # boons that Trade-In took, the last one last; none of them is offered again
    redone: tuple[int, ...] = ()  # battles that could not be made as they were shown, and were rolled anew
    extra_boons: int = 0  # more to pick from, of the achievements when it was opened
