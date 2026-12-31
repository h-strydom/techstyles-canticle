"""The script that reports from inside the game, and what its file says.

The players with your team number are your side. A battle is won when every enemy is defeated and your side is not.
A defeat is for ever, and a goal that was reached marks its enemy as defeated by a trigger of its own, so the game
need not name a winner: what it names may be who leads by score.

A battle is never lost by closing or restarting the game, and "defeated" alone does not tell that from being destroyed:
a quit among players who fight on reads as defeated (F-0053). So the report also says what you still had while you were
in the game. It is lost by itself when you are defeated, had nothing left, and no ally fights on. A duel that has ended
with you defeated and the enemy not is lost whatever was left: there only destruction was seen to do that, and the value
left is often from before the last thing fell. In every other end that concerns you, the player says what happened: you
loaded it again, or take it as a loss.
"""

import math
import re
import struct
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import Enum
from importlib.resources import files
from typing import cast

from crucible.king import MOST_POPULATION, VARIABLE, KingBonus, per_player
from crucible.record import Record
from crucible.report_numbers import COURSE, KILLER, MINUTES, NAMES, reading

MAGIC, VERSION = 7341, 7  # The old Crucible wrote version 1.
MOST = 8  # players, all of whom the file always holds
FORM = struct.Struct("<7i" + "4i" * MOST + "f")  # the start of the file, which says how it ends
_POINTS = MOST * MINUTES * len(COURSE)  # of the course, behind the numbers
LARGEST = 10**9  # no number of a match comes near it; one beyond is not kept
# Version 7 has the numbers of each player behind what version 6 holds. Versions 4 and 5 held how much of a player was
# broken where 6 holds when he fell, and 4 no last number. They are still read, so that a win in an older scenario stays
# a win.
_FORMS = {VERSION: FORM, 6: FORM, 5: struct.Struct("<7i" + "3if" * MOST + "f"), 4: struct.Struct("<7i" + "3if" * MOST)}
_WITH_LEFT = 5  # the first version that says what you still had
_WITH_FELL = 6  # and when each one fell
_WITH_NUMBERS = 7
_UNKNOWN = -1.0  # what you still had, when the report does not say
# What the game's script calls each difficulty.
DIFFICULTY = {4: "easiest", 3: "standard", 2: "moderate", 1: "hard", 0: "hardest", -1: "extreme"}
_HEAD, _EACH = 7, 4


class Outcome(Enum):
    """What we know about a battle."""

    NOT_SEEN = "not seen"  # no report of this battle yet
    PLAYING = "playing"  # the last report came from a running match
    WON = "won"
    LOST = "lost"  # you were destroyed
    ALLY = "ally plays on"  # you are out with nothing left, and your ally can still win
    NO_WINNER = "no winner"  # for you it has ended, and the game did not clearly say how


@dataclass(frozen=True)
class Tally(Record):
    """What one player did in a battle. A name that is missing was not recorded, which does not say 0.

    `course` holds, under each name of COURSE, one value for each minute from the start, or None for a minute in which
    it was not recorded.
    """

    numbers: Mapping[str, int] = field(default_factory=dict[str, int])
    course: Mapping[str, tuple[int | None, ...]] = field(default_factory=dict[str, tuple[int | None, ...]])


@dataclass(frozen=True)
class Report:
    """The outcome, the last game second that was seen (-1 for none), and at an end what the game said.

    `defeated` holds for each enemy, in the order of the players, whether he fell while you still stood, whoever
    brought him down. Who fell after you does not count.
    """

    outcome: Outcome
    second: int = 0
    said: str = ""
    difficulty: str = ""  # as the match was played, or nothing when the game does not say
    defeated: tuple[bool, ...] = ()
    version: int = 0  # of the script that wrote it
    players: tuple[Tally, ...] = ()  # in the order of the players, from version 7 on


def script(
    mark: int, teams: Sequence[int] = (1, 2), kings: KingBonus | None = None, population: tuple[int, int] = (200, 200)
) -> str:
    """Return the XS script of a battle. `kings` is given for a battle for the King.

    `population` is the limit of the scenario, yours and that of a computer player.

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
    hunt = (
        ()
        if kings is None
        else (
            (r"(?m)^const bool cKings = false;", "const bool cKings = true;"),
            (r"(?m)^const bool cKingStock = false;", f"const bool cKingStock = {str(kings.stock).lower()};"),
            (r"(?m)^const int cKingTrickle = 0;", f"const int cKingTrickle = {kings.trickle};"),
            (r"(?m)^const int cKingRoom = 0;", f"const int cKingRoom = {kings.room};"),
        )
    )
    for pattern, new in (
        *hunt,
        (r"(?ms)^float crucibleKillsOf\(.*?^\}\n", per_player("crucibleKillsOf", "Kills")),
        (r"(?ms)^float crucibleRazedOf\(.*?^\}\n", per_player("crucibleRazedOf", "Razings")),
        (r"(?m)^const int cKingVariable = 8;", f"const int cKingVariable = {VARIABLE};"),
        (r"(?m)^const int cCrucibleLimit = 200;", f"const int cCrucibleLimit = {population[1]};"),
        (r"(?m)^const int cCrucibleYours = 200;", f"const int cCrucibleYours = {population[0]};"),
        (r"(?m)^const int cCrucibleMost = 500;", f"const int cCrucibleMost = {MOST_POPULATION};"),
        (r"(?m)^const int cKillerAt = 0;", f"const int cKillerAt = {NAMES.index(KILLER)};"),
        (r"(?m)^const int cNumbers = 1;", f"const int cNumbers = {len(NAMES)};"),
        (r"(?ms)^void crucibleCount\(.*?^\}\n", reading()),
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
    fell: int  # the second at which he was first seen defeated or out, or -1 where the report does not say


def _players(numbers: Sequence[int | float], count: int, version: int) -> list[_Player]:
    found: list[_Player] = []
    for place in range(count):
        team, in_game, defeated, last = numbers[_HEAD + _EACH * place : _HEAD + _EACH * (place + 1)]
        fell = int(last) if version >= _WITH_FELL else -1
        found.append(_Player(int(team), bool(in_game), bool(defeated), fell))
    return found


def _fell_in_time(you: _Player, enemy: _Player) -> bool:
    """Say whether an enemy fell while you still stood: before you were defeated, or left the match."""
    return enemy.defeated and (you.fell < 0 or 0 <= enemy.fell <= you.fell)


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
    if len(players) == 2 and not running and you.defeated and not theirs[0].defeated:  # noqa: PLR2004 a duel
        return Outcome.LOST
    if you.defeated or (running and not you.in_game):
        winner_is_ours = 0 < winner <= len(players) and players[winner - 1].team == you.team
        return _when_out(ours, theirs, winner_is_ours, left)
    return Outcome.PLAYING if running else Outcome.NO_WINNER


def _counted(value: float) -> int | None:
    return round(value) if math.isfinite(value) and 0 <= value <= LARGEST else None


def _course(points: Sequence[float], minutes: int) -> dict[str, tuple[int | None, ...]]:
    each, end = len(COURSE), minutes * len(COURSE)
    return {name: tuple(map(_counted, points[at:end:each])) for at, name in enumerate(COURSE)}


def _tallies(rest: bytes, players: Sequence[_Player]) -> tuple[Tally, ...] | None:
    """Give what follows the start of a file: the numbers and the course. None for one that is not whole."""
    if len(rest) < 4:  # noqa: PLR2004 the count of the numbers
        return None
    count = int.from_bytes(rest[:4], "little")
    form = f"<i{MOST * count}fi{_POINTS}f"
    if not 0 < count <= len(NAMES) or len(rest) != struct.calcsize(form):
        return None
    values = struct.unpack(form, rest)
    numbers = cast("tuple[float, ...]", values[1 : 1 + MOST * count])
    minutes = min(max(cast("int", values[1 + MOST * count]), 0), MINUTES)
    points = cast("tuple[float, ...]", values[2 + MOST * count :])
    found: list[Tally] = []
    for place, player in enumerate(players):
        named = {"team": player.team, "defeated": int(player.defeated)}
        if player.fell >= 0:
            named["second_of_fall"] = player.fell
        for name, value in zip(NAMES, numbers[count * place : count * (place + 1)], strict=False):
            if (kept := _counted(value)) is not None:
                named[name] = kept
        each = MINUTES * len(COURSE)
        found.append(Tally(named, _course(points[each * place : each * (place + 1)], minutes)))
    return tuple(found)


def read(content: bytes, mark: int, *, cut: bool = False) -> Report:
    """Read a report file. One that is half written, foreign or of another battle says nothing.

    With `cut`, a file whose start is whole counts though its numbers are not: the battle keeps none then. It is for a
    file that stays like that, so that a script that could not write them all does not cost the result.
    """
    version = int.from_bytes(content[4:8], "little")
    form = _FORMS.get(version)
    more = version >= _WITH_NUMBERS
    if form is None or len(content) < form.size or (not more and len(content) != form.size):
        return Report(Outcome.NOT_SEEN)
    numbers = cast("tuple[int | float, ...]", form.unpack(content[: form.size]))
    magic, version, its_mark, second, count, difficulty, winner = (int(each) for each in numbers[:_HEAD])
    if (magic, its_mark) != (MAGIC, mark) or not 1 < count <= MOST:
        return Report(Outcome.NOT_SEEN)
    players = _players(numbers, count, version)
    tallies = _tallies(content[form.size :], players) if more else ()
    if tallies is None:
        if not cut:
            return Report(Outcome.NOT_SEEN)
        tallies = ()
    left = float(numbers[-1]) if version >= _WITH_LEFT else _UNKNOWN
    if len({each.team for each in players}) < 2:  # noqa: PLR2004 there is nobody to fight
        return Report(Outcome.NOT_SEEN)
    outcome = _outcome(second, winner, players, left)
    said = ""
    if outcome is not Outcome.PLAYING:
        out = [f"{n}" if each.fell < 0 else f"{n} at {each.fell}" for n, each in enumerate(players, 1) if each.defeated]
        said = f"winner {winner}, defeated {', '.join(out) or 'nobody'}, second {second}"
        said += "" if left < 0 else f", you had {left:.0f} left"
    you = players[0]
    defeated = tuple(_fell_in_time(you, each) for each in players if each.team != you.team)
    return Report(outcome, second, said, DIFFICULTY.get(difficulty, ""), defeated, version, tallies)
