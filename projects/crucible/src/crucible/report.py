"""The script that reports from inside the game, and what its file says.

The players with your team number are your side. A battle is won when every enemy is defeated and your side is not.
A defeat is for ever, and a goal that was reached marks its enemy as defeated by a trigger of its own, so the game
need not name a winner: what it names may be who leads by score. A battle is lost when your whole side is defeated and
not every enemy. It is also lost when the match ends, you are defeated and the game names an enemy.

A computer player resigns when he loses (F-0018), which in a duel ends the match with nobody defeated. So a match that
was seen running, has ended and names you, who are not defeated, is won, if only one enemy was not defeated yet.
Whenever you left, it named an enemy (F-0053).

Everything else is no result. After a quit, and after a resignation in a duel, the game names an enemy and holds nobody
as defeated, so both end without a result here, and the player says which it was. So does an end that names your ally.
A resignation while others play on reads as a defeat.
"""

import math
import re
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from importlib.resources import files
from typing import cast

MAGIC, VERSION = 7341, 4  # The old Crucible wrote version 1.
MOST = 8  # players, all of whom the file always holds
FORM = struct.Struct("<7i" + "3if" * MOST)
# What the game's script calls each difficulty.
DIFFICULTY = {4: "easiest", 3: "standard", 2: "moderate", 1: "hard", 0: "hardest", -1: "extreme"}
_HEAD, _EACH = 7, 4


class Outcome(Enum):
    """What we know about a battle."""

    NOT_SEEN = "not seen"  # no report of this battle yet
    PLAYING = "playing"  # the last report came from a running match
    WON = "won"
    LOST = "lost"  # you were defeated
    NO_WINNER = "no winner"  # the match ended, and the game did not clearly say who won it


@dataclass(frozen=True)
class Report:
    """The outcome, the last game second that was seen (-1 for none), and at an end what the game said.

    `broken` holds for each enemy, in the order of the players, how much of him you destroyed yourself, fallen or not,
    and `defeated` whether he is, whoever did it.
    """

    outcome: Outcome
    second: int = 0
    said: str = ""
    broken: tuple[float, ...] = ()
    difficulty: str = ""  # as the match was played, or nothing when the game does not say
    defeated: tuple[bool, ...] = ()


def script(mark: int, teams: Sequence[int] = (1, 2)) -> str:
    """Return the XS script of a battle.

    Raises:
        ValueError: the number does not fit into a script, or the script has no place for what is filled in.
    """
    if not 0 < mark < 10**9:
        raise ValueError("A number in a script has at most 9 digits.")
    if not 1 < len(teams) <= MOST:
        raise ValueError(f"A battle has 2 to {MOST} players.")
    text = (files("crucible") / "report.xs").read_text(encoding="utf-8")
    cases = "".join(
        f"    if (p == {n}) {{\n        return ({team});\n    }}\n" for n, team in enumerate(teams, start=1)
    )
    for pattern, new in (
        (r"(?m)^const int cMark = 0;", f"const int cMark = {mark};"),
        (r"(?m)^const int cPlayers = 2;", f"const int cPlayers = {len(teams)};"),
        (r"(?m)^    return \(p\);\n", f"{cases}    return (0);\n"),
    ):
        text, count = re.subn(pattern, new, text)
        if count != 1:
            raise ValueError("The script has no place for what the app fills in.")
    return text


@dataclass(frozen=True)
class _Player:
    team: int
    in_game: bool
    defeated: bool
    broken: float


def _part(value: float) -> float:
    return min(1.0, max(0.0, value)) if math.isfinite(value) else 0.0


def _players(numbers: Sequence[int | float], count: int) -> list[_Player]:
    found: list[_Player] = []
    for place in range(count):
        team, in_game, defeated, broken = numbers[_HEAD + _EACH * place : _HEAD + _EACH * (place + 1)]
        found.append(_Player(int(team), bool(in_game), bool(defeated), _part(broken)))
    return found


def _outcome(second: int, winner: int, players: Sequence[_Player]) -> Outcome:
    ours = [n for n, each in enumerate(players, start=1) if each.team == players[0].team]
    theirs = [n for n in range(1, len(players) + 1) if n not in ours]
    running = any(each.in_game for each in players)
    side_out = all(players[n - 1].defeated for n in ours)
    enemies_out = all(players[n - 1].defeated for n in theirs)
    if second >= 0 and enemies_out and not side_out:
        return Outcome.WON
    if second >= 0 and not enemies_out:
        ended_as_ours = not running and winner in ours
        if (side_out and not ended_as_ours) or (not running and players[0].defeated and winner in theirs):
            return Outcome.LOST
        # With more enemies standing, it was not the last of them who gave up. A quit there was never seen.
        standing = sum(not players[n - 1].defeated for n in theirs)
        if not running and winner == 1 and not players[0].defeated and standing == 1:
            return Outcome.WON
    return Outcome.PLAYING if running else Outcome.NO_WINNER


def read(content: bytes, mark: int) -> Report:
    """Read a report file. One that is half written, foreign or of another battle says nothing."""
    if len(content) != FORM.size:
        return Report(Outcome.NOT_SEEN)
    numbers = cast("tuple[int | float, ...]", FORM.unpack(content))
    magic, version, its_mark, second, count, difficulty, winner = (int(each) for each in numbers[:_HEAD])
    if (magic, version, its_mark) != (MAGIC, VERSION, mark) or not 1 < count <= MOST:
        return Report(Outcome.NOT_SEEN)
    players = _players(numbers, count)
    if len({each.team for each in players}) < 2:  # noqa: PLR2004 there is nobody to fight
        return Report(Outcome.NOT_SEEN)
    outcome = _outcome(second, winner, players)
    said = ""
    if outcome is not Outcome.PLAYING:
        out = [n for n, each in enumerate(players, start=1) if each.defeated]
        said = f"winner {winner}, defeated {', '.join(map(str, out)) or 'nobody'}, second {second}"
    enemies = [each for each in players if each.team != players[0].team]
    broken, defeated = tuple(each.broken for each in enemies), tuple(each.defeated for each in enemies)
    return Report(outcome, second, said, broken, DIFFICULTY.get(difficulty, ""), defeated)
