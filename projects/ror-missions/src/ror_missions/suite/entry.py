"""What a test of the suite says about itself. A new test is a new `Entry` in one of the lists, and nothing else."""

from collections.abc import Callable
from dataclasses import dataclass

from ror_missions.our_scripts import script
from ror_missions.suite.cell import Cell
from scenarios.rome import Seat

ALLY, NEUTRAL, ENEMY = 0, 1, 3


@dataclass(frozen=True)
class Part:
    """A player in a test. Tests that name the same part share the player."""

    seat: Seat
    shared: bool = False  # He takes part in many tests, so he gets a Town Center far from all of them.


def ours(name: str, runs: str = "still", *, food: int = 0, wood: int = 0) -> Part:
    """Make a computer player with a script of ours, and with nothing on the map but what the test gives him."""
    return Part(Seat(name, "ASSYRIAN-CIV", script=script(runs), food=food, wood=wood))


# The person does nothing. Triggers move his soldiers, and his number is always 1.
PERSON = Part(Seat("Person", "HITTITE-CIV", human=True, food=2000, wood=2000), shared=True)
FOE = Part(Seat("Foe", "ASSYRIAN-CIV", script=script("still")), shared=True)
FRIEND = Part(Seat("Friend", "HITTITE-CIV", script=script("still")), shared=True)
STANCES = {(PERSON, FOE): ENEMY, (PERSON, FRIEND): ALLY, (FOE, FRIEND): NEUTRAL}


@dataclass(frozen=True)
class Entry:
    """One test: a claim that comes out good or failed.

    `claim` is a sentence that is true when the test is good. `size` is that of its cell in tiles. `enemies` names
    pairs of parts that fight. All others leave each other alone.
    """

    name: str
    claim: str
    size: tuple[int, int]
    parts: tuple[Part, ...]
    build: Callable[[Cell], None]
    enemies: tuple[tuple[Part, Part], ...] = ()
    broken: bool = False  # It has to come out as failed. Otherwise the suite cannot find a failure.
    locked: bool = False  # Its map locks the alliances, so it shares one only with others that do.
