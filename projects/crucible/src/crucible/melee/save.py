"""What the player keeps of the Grand Melee."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.melee.fought import Fought, Taken
from crucible.melee.model import Item, Rolled
from crucible.mixing.model import Mixing
from crucible.record import Record
from crucible.run.model import Run


@dataclass(frozen=True)
class Save(Record):
    """All of it. A change gives a new value, so that the file is written from one whole state."""

    rolls: int = 0  # how many battles were rolled, which numbers the next one
    current: Rolled | None = None
    previous: Rolled | None = None  # the roll before, which can be brought back
    playing: Rolled | None = None  # the battle in the game, as it was started
    playing_as: Taken | None = None  # and what it had besides its roll
    mark: int = 0  # of the load of `playing`; its report carries the same
    potential_max: int = 0  # the highest Potential that is open
    potential: int | None = None  # the one that the player chose, or None for the highest
    chaos: int = 0  # and his Chaos
    asked: str = ""  # the version of the program that last offered to recalculate
    won: int = 0
    lost: int = 0
    dry: int = 0  # wins in a row that brought no item
    wins: int = 0  # toward the next Crucible run
    runs: int = 0  # Crucible runs that wait
    purse: Mapping[str, int] = field(default_factory=dict[str, int])
    items: tuple[Item, ...] = ()  # every item that was drawn, as it came
    owned: Mapping[str, str] = field(default_factory=dict[str, str])  # the rarity of each item that is owned
    worn: tuple[str, ...] = ()  # in the order in which they were put on
    upgrades: Mapping[str, int] = field(
        default_factory=dict[str, int]
    )  # levels bought in the Glory Store, or of Crown upgrades
    mastered: tuple[str, ...] = ()  # those that are mastered besides
    refunded: int = 0  # the level of Second Thoughts at which the Glory Store was last refunded
    opened: tuple[str, ...] = ()  # entries of the menus that the player has opened, which carry no mark any more
    mixing: Mixing = field(default_factory=Mixing)
    run: Run | None = None  # the Crucible run that is open
    prizes: tuple[Item, ...] = ()  # of which one is picked after a run
    name: str = ""  # what the player calls this save; without one it goes by its civilization
    played: str = ""  # when it was last opened, in UTC as ISO 8601, or never
    battles: tuple[Fought, ...] = ()  # all that have a result, the oldest first; never cut
    feats_paid: Mapping[str, tuple[int, ...]] = field(default_factory=dict[str, tuple[int, ...]])  # steps, by feat
    runs_started: int = 0  # Crucible runs, which `runs` cannot tell: it holds those that wait
    runs_finished: int = 0  # of them, those that were won to the end
    run_battles: tuple[Fought, ...] = ()  # of the Crucible; the feats and History read `battles` alone
    accepted: tuple[str, ...] = ()  # achievements that were met and that the player took
