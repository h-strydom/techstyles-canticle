"""The script that reports from inside the game, and what its file says.

The one rule: a result counts only when the match was seen running and then ended, the game's condition "player
defeated" holds for exactly one player, and the game names the other one as the winner. Everything else is no result.
The winner alone is not enough, because until somebody has won the game names who leads. Whether a quit leaves both
players not defeated was not yet seen in the game.
"""

import re
import struct
from dataclasses import dataclass
from enum import Enum
from importlib.resources import files
from typing import cast

from crucible.field import ENEMY, YOU

MAGIC, VERSION = 7341, 3  # The old Crucible wrote version 1.
FORM = struct.Struct("<9i")


class Outcome(Enum):
    """What we know about a battle."""

    NOT_SEEN = "not seen"  # no report of this battle yet
    PLAYING = "playing"  # the last report came from a running match
    WON = "won"
    LOST = "lost"  # you were defeated or resigned
    NO_WINNER = "no winner"  # the match ended, and the game did not clearly say who won it


@dataclass(frozen=True)
class Report:
    """The outcome, the last game second that was seen (-1 for none), and at an end what the game said."""

    outcome: Outcome
    second: int = 0
    said: str = ""


def script(mark: int) -> str:
    """Return the XS script of a battle.

    Raises:
        ValueError: the number does not fit into a script, or the script has no place for it.
    """
    if not 0 < mark < 10**9:
        raise ValueError("A number in a script has at most 9 digits.")
    text = (files("crucible") / "report.xs").read_text(encoding="utf-8")
    text, count = re.subn(r"(?m)^const int cMark = 0;", f"const int cMark = {mark};", text)
    if count != 1:
        raise ValueError("The script has no place for the number of the battle.")
    return text


def read(content: bytes, mark: int) -> Report:
    """Read a report file. One that is half written, foreign or of another battle says nothing."""
    if len(content) != FORM.size:
        return Report(Outcome.NOT_SEEN)
    numbers = cast("tuple[int, ...]", FORM.unpack(content))
    magic, version, its_mark, second, you, enemy, winner, you_defeated, enemy_defeated = numbers
    if (magic, version, its_mark) != (MAGIC, VERSION, mark):
        return Report(Outcome.NOT_SEEN)
    if you or enemy:
        return Report(Outcome.PLAYING, second)
    said = f"winner {winner}, you defeated {you_defeated}, enemy defeated {enemy_defeated}, second {second}"
    outcome = Outcome.NO_WINNER
    if second >= 0 and bool(you_defeated) != bool(enemy_defeated):
        named, ending = (ENEMY, Outcome.LOST) if you_defeated else (YOU, Outcome.WON)
        if winner == named:
            outcome = ending
    return Report(outcome, second, said)
