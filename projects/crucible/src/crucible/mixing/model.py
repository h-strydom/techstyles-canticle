"""Each civilization of the player in his version of it, and what he has for it, as plain values."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.record import Record

FIRST = "Britons"  # what everybody starts with


@dataclass(frozen=True)
class Swap(Record):
    """A piece that stands in the slot of one of the civilization's own pieces."""

    base: str  # the key of the own piece, which names the slot
    piece: str


@dataclass(frozen=True)
class Moved(Record):
    """A unique technology slot that is researched in another age than its piece says."""

    base: str
    age: str


@dataclass(frozen=True)
class Taken(Record):
    """A place whose piece stands in a higher version than Normal."""

    base: str
    version: str


@dataclass(frozen=True)
class Mix(Record):
    """The player's version of a civilization. `swaps` are in the order in which they were put in."""

    civ: str
    swaps: tuple[Swap, ...] = ()
    moved: tuple[Moved, ...] = ()
    versions: tuple[Taken, ...] = ()
    added: tuple[str, ...] = ()  # pieces of others that stand beside the own ones
    twice: str = ""  # the key of the own slot whose bonus counts twice
    lost: str = ""  # the technology of the Lost Art


@dataclass(frozen=True)
class Mixing(Record):
    """All that the save keeps of the player's civilizations.

    There is one version of each civilization. `raised` holds the best version of a piece that he improved, `beaten`
    the best of each that an enemy had whom he beat, and `unlocked` the civilizations that he has besides the main one.
    No enemy has a higher version yet, so nothing writes `beaten`.
    """

    civ: str = FIRST  # the one that was chosen last on Your Civs, which is changed there
    mixes: tuple[Mix, ...] = ()
    raised: Mapping[str, str] = field(default_factory=dict[str, str])
    beaten: Mapping[str, str] = field(default_factory=dict[str, str])
    unlocked: tuple[str, ...] = ()
    main: str = ""  # the civilization that goes into battle, if it is another than `civ`

    def of(self, civ: str) -> Mix:
        """Give the version of a civilization, the unchanged one if nothing was done to it."""
        return next((each for each in self.mixes if each.civ == civ), Mix(civ))

    def keeping(self, mix: Mix) -> tuple[Mix, ...]:
        """Give the versions with this one in place of the one of its civilization."""
        others = tuple(each for each in self.mixes if each.civ != mix.civ)
        kept = mix.swaps or mix.moved or mix.versions or mix.added or mix.twice or mix.lost
        return (*others, mix) if kept else others
