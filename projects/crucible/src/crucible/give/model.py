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
    place: int | None = None  # Which of a unit's places to be trained is meant.


@dataclass(frozen=True)
class Gift:
    """Units that stand at the player's start."""

    age: int
    unit: int
    count: int


type Command = Change | Gift
