"""What the script does for a player, one thing at a time."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Change:
    """One `xsEffectAmount`, from an age on (0 is the Dark Age)."""

    age: int
    effect: str
    target: int
    what: str
    value: float
    shared: bool = False  # Every ally of the player gets it too.
    of: int = 0  # The player whose age it waits for. 0: the one who gets it.
    uncapped: bool = False  # No cap cuts it.
    place: int | None = None  # Which of a unit's places to be trained is meant.


@dataclass(frozen=True)
class Gift:
    """Units that stand at the player's start."""

    age: int
    unit: int
    count: int


@dataclass(frozen=True)
class Lasting:
    """What the script does once a second from an age on, so that nothing later undoes it.

    "off" keeps a unit or building from being made. "gold" moves what a unit costs in food, wood and stone into gold,
    and "no_gold" moves its gold into the one of them that it costs most of. "nothing" keeps a player resource at 0,
    and `unit` is then its number.
    """

    age: int
    unit: int
    how: str


type Command = Change | Gift | Lasting
