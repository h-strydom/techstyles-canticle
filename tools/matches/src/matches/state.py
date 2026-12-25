"""Reads the file that our script in the game writes: the state of both players in each game second."""

import struct
from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

START, STATE, UNITS, LIMIT = 1001, 1002, 1003, 1004
FILE_FORMAT = 1
PLAYERS = (1, 2)

# The order in which installed/canticle-match.xs writes them.
_HEAD = struct.Struct("<5i")
_START = struct.Struct("<6i")
_PLAYER = struct.Struct("<i24f6i")
_STATE_BYTES = _HEAD.size + 2 * _PLAYER.size


class StateError(Exception):
    """The file of the script is not in the form that we know."""


@dataclass(frozen=True)
class Start:
    """What the script saw when the match began."""

    seed: int
    difficulty: int
    limit: int
    civilizations: tuple[int, ...]
    names: tuple[str, ...]


@dataclass(frozen=True)
class State:
    """The whole file, as far as it is written."""

    start: Start | None
    seconds: Sequence[int]
    in_game: tuple[bool, bool]
    victor: int
    limit_reached: bool
    cut: bool

    @property
    def ended(self) -> bool:
        """Whether the match is over. Then, and only then, `victor` is the winner and not the leader."""
        return bool(self.seconds) and not any(self.in_game)

    @property
    def winner(self) -> int | None:
        """The player who won. None while the match runs, and when only the time limit ended it."""
        return self.victor if self.ended and not self.limit_reached and self.victor in PLAYERS else None

    @property
    def missing(self) -> int:
        """How many game seconds have no record."""
        return max(self.seconds) + 1 - len(set(self.seconds)) if self.seconds else 0


def _start(content: bytes, at: int) -> tuple[Start, int]:
    numbers = cast("tuple[int, ...]", _START.unpack_from(content, at))
    version, seed, _players, _victory, difficulty, limit = numbers
    if version != FILE_FORMAT:
        raise StateError(f"The script writes version {version} of its file, and we read version {FILE_FORMAT}.")
    at += _START.size
    civilizations: list[int] = []
    names: list[str] = []
    for _ in PLAYERS:
        civilization, _type, length = struct.unpack_from("<3i", content, at)
        at += 12
        if at + length > len(content):
            raise struct.error
        civilizations.append(civilization)
        names.append(content[at : at + length].decode(errors="replace"))
        at += length
    return Start(seed, difficulty, limit, tuple(civilizations), tuple(names)), at


def _after_units(content: bytes, at: int) -> int:
    at += 4  # the player
    while struct.unpack_from("<i", content, at) != (-1,):
        at += 8
    return at + 4


def read(content: bytes) -> State:
    """Read a file of the script. A last record that is only half written is left out.

    Raises:
        StateError: The file has something that we do not know.
    """
    at, start, seconds = 0, None, list[int]()
    in_game, victor, limit_reached, cut = (True, True), 0, False, False
    while at < len(content):
        try:
            kind, second, _milliseconds, _turn, leader = cast("tuple[int, ...]", _HEAD.unpack_from(content, at))
            body = at + _HEAD.size
            if kind == START:
                start, at = _start(content, body)
            elif kind == STATE:
                in_game = (
                    _PLAYER.unpack_from(content, body)[0] != 0,
                    _PLAYER.unpack_from(content, body + _PLAYER.size)[0] != 0,
                )
                at += _STATE_BYTES
                seconds.append(second)
                victor = leader
            elif kind == UNITS:
                at = _after_units(content, body)
            elif kind == LIMIT:
                at, limit_reached = body, True
            else:
                raise StateError(f"There is no record of kind {kind}. It stands at byte {at} of the state file.")
        except struct.error:
            cut = True
            break
    return State(start, seconds, in_game, victor, limit_reached, cut)
