"""What the player keeps of the Grand Melee."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.melee.model import Rolled


@dataclass(frozen=True)
class Save:
    """All of it. A change gives a new value, so that the file is written from one whole state."""

    rolls: int = 0  # how many battles were rolled, which numbers the next one
    current: Rolled | None = None
    previous: Rolled | None = None  # the roll before, which can be brought back
    playing: Rolled | None = None  # the battle in the game, as it was started
    potential_max: int = 0  # the highest Potential that is open
    won: int = 0
    lost: int = 0
    wins: int = 0  # toward the next Crucible run
    runs: int = 0  # Crucible runs that wait
    purse: Mapping[str, int] = field(default_factory=dict[str, int])
