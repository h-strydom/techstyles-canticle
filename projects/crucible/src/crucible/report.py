"""The script that reports from inside the game, and what its file says.

The players with your team number are your side. A battle is won when every enemy is defeated and your side is not.
A defeat is for ever, and a goal that was reached marks its enemy as defeated by a trigger of its own, so the game
need not name a winner: what it names may be who leads by score. A computer player resigns when he loses (F-0018), so a
match that was seen running, has ended, names you, who are not defeated, and leaves one enemy not defeated is won too.

A battle is never lost by closing or restarting the game, and "defeated" alone does not tell that from being destroyed:
a quit among players who fight on reads as defeated (F-0053). So the report also says what you still had while you were
in the game. It is lost by itself only when you are defeated, had nothing left, and no ally fights on. In every other
end that concerns you, the player says what happened: you loaded it again, or take it as a loss.
"""

import math
import re
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
from importlib.resources import files
from typing import cast

MAGIC, VERSION = 7341, 5  # The old Crucible wrote version 1.
MOST = 8  # players, all of whom the file always holds
FORM = struct.Struct("<7i" + "3if" * MOST + "f")
# Version 4 is the same without the last number. It is still read, so that a win in an older scenario stays a win.
_WITHOUT_LEFT = struct.Struct("<7i" + "3if" * MOST)
_UNKNOWN = -1.0  # what you still had, when the report does not say
# What the game's script calls each difficulty.
DIFFICULTY = {4: "easiest", 3: "standard", 2: "moderate", 1: "hard", 0: "hardest", -1: "extreme"}
_HEAD, _EACH = 7, 4


class Outcome(Enum):
    """What we know about a battle."""

    NOT_SEEN = "not seen"  # no report of this battle yet
    PLAYING = "playing"  # the last report came from a running match
    WON = "won"
    LOST = "lost"  # you were defeated and had nothing left
    ALLY = "ally plays on"  # you are out with nothing left, and your ally can still win
    NO_WINNER = "no winner"  # for you it has ended, and the game did not clearly say how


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


def _when_out(ours: Sequence[_Player], theirs: Sequence[_Player], winner_is_ours: bool, left: float) -> Outcome:
    """Say what holds once you are defeated or gone, and the enemies are not all defeated."""
    running = any(each.in_game for each in (*ours, *theirs))
    ally_fights = any(each.in_game and not each.defeated for each in ours[1:])
    if left == 0 and ally_fights:
        return Outcome.ALLY
    if left == 0 and ours[0].defeated and (running or not winner_is_ours):
        return Outcome.LOST
    return Outcome.NO_WINNER


def _outcome(second: int, winner: int, players: Sequence[_Player], left: float) -> Outcome:
    you = players[0]
    ours = [each for each in players if each.team == you.team]
    theirs = [each for each in players if each.team != you.team]
    running = any(each.in_game for each in players)
    if second < 0:  # it was over before the game was seen running
        return Outcome.PLAYING if running else Outcome.NO_WINNER
    if all(each.defeated for each in theirs) and not all(each.defeated for each in ours):
        return Outcome.WON
    if you.defeated or (running and not you.in_game):
        winner_is_ours = 0 < winner <= len(players) and players[winner - 1].team == you.team
        return _when_out(ours, theirs, winner_is_ours, left)
    # With more enemies standing, it was not the last of them who gave up. A quit there was never seen.
    if not running and winner == 1 and sum(not each.defeated for each in theirs) == 1:
        return Outcome.WON
    return Outcome.PLAYING if running else Outcome.NO_WINNER


def read(content: bytes, mark: int) -> Report:
    """Read a report file. One that is half written, foreign or of another battle says nothing."""
    form = {FORM.size: (FORM, VERSION), _WITHOUT_LEFT.size: (_WITHOUT_LEFT, VERSION - 1)}.get(len(content))
    if form is None:
        return Report(Outcome.NOT_SEEN)
    numbers = cast("tuple[int | float, ...]", form[0].unpack(content))
    magic, version, its_mark, second, count, difficulty, winner = (int(each) for each in numbers[:_HEAD])
    if (magic, version, its_mark) != (MAGIC, form[1], mark) or not 1 < count <= MOST:
        return Report(Outcome.NOT_SEEN)
    players = _players(numbers, count)
    left = float(numbers[-1]) if form[1] == VERSION else _UNKNOWN
    if len({each.team for each in players}) < 2:  # noqa: PLR2004 there is nobody to fight
        return Report(Outcome.NOT_SEEN)
    outcome = _outcome(second, winner, players, left)
    said = ""
    if outcome is not Outcome.PLAYING:
        out = [n for n, each in enumerate(players, start=1) if each.defeated]
        said = f"winner {winner}, defeated {', '.join(map(str, out)) or 'nobody'}, second {second}"
        said += "" if left < 0 else f", you had {left:.0f} left"
    enemies = [each for each in players if each.team != players[0].team]
    broken, defeated = tuple(each.broken for each in enemies), tuple(each.defeated for each in enemies)
    return Report(outcome, second, said, broken, DIFFICULTY.get(difficulty, ""), defeated)
