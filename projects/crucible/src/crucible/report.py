"""The script that reports from inside the game, and what its file says.

The one rule: a result counts only when the script saw the match end and name a winner. Everything else, also a crash,
a quit and a missing file, is no result, and never a loss.
"""

import re
import struct
from dataclasses import dataclass
from enum import Enum
from importlib.resources import files
from typing import cast

from crucible.field import ENEMY, YOU

MAGIC, VERSION = 7341, 2  # The old Crucible wrote version 1.
FORM = struct.Struct("<7i")


class Outcome(Enum):
    """What we know about a battle."""

    NOT_SEEN = "not seen"  # no report of this battle yet
    PLAYING = "playing"  # the last report came from a running match
    WON = "won"
    LOST = "lost"  # you were defeated or resigned
    NO_WINNER = "no winner"  # the match ended, and the game named neither player


@dataclass(frozen=True)
class Report:
    """The outcome, and the last game second that the script saw."""

    outcome: Outcome
    second: int = 0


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
    magic, version, its_mark, second, you, enemy, winner = cast("tuple[int, ...]", FORM.unpack(content))
    if (magic, version, its_mark) != (MAGIC, VERSION, mark):
        return Report(Outcome.NOT_SEEN)
    if you or enemy:
        return Report(Outcome.PLAYING, second)  # The winner that the game names here is only who leads.
    ends = {YOU: Outcome.WON, ENEMY: Outcome.LOST}
    return Report(ends.get(winner, Outcome.NO_WINNER), second)
