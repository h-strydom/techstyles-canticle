"""Reads the file that our script in the game writes: the state of both players in each game second.

The game lets the file grow to 1 MiB and then drops the rest without a word (F-0029). See `FULL`.
"""

import struct
from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

START, STATE, UNITS, LIMIT, ALL, RECORD = 1001, 1002, 1003, 1004, 1005, 1006
FILE_FORMATS = (2, 3)  # the second one brought the mark
FULL = 2**20 - 300  # a record more may not fit
PLAYERS = (1, 2)
_WHOLE, _FRACTION, _TEXT, _PLACE, _NUMBERS = 1, 2, 3, 4, 5  # the values in a record of a test

# The order in which installed/canticle-match.xs writes them.
_HEAD = struct.Struct("<4i")
_START = struct.Struct("<6i")
_PLAYER = struct.Struct("<i10f")
_MORE = struct.Struct("<14f6i")


class StateError(Exception):
    """The file of the script is not in the form that we know."""


@dataclass(frozen=True)
class Start:
    """What the script saw when the match began."""

    seed: int
    difficulty: int
    limit: int
    civilizations: tuple[int, ...]
    mark: int | None  # a short hash of the map and all scripts, as the script that plays has it


type Value = int | float | str | tuple[float, ...]


@dataclass(frozen=True)
class Record:
    """What the script of a test noted at one moment."""

    second: int
    milliseconds: int
    name: str
    values: tuple[Value, ...]


@dataclass(frozen=True)
class State:
    """The whole file, as far as it is written."""

    start: Start | None
    seconds: Sequence[int]
    in_game: tuple[bool, bool]
    victor: int
    limit_reached: bool
    cut: bool
    records: tuple[Record, ...]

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
    if version not in FILE_FORMATS:
        raise StateError(f"The script writes version {version} of its file, and we read {FILE_FORMATS}.")
    at += _START.size
    mark = None
    if version != FILE_FORMATS[0]:
        (mark,) = struct.unpack_from("<i", content, at)
        at += 4
    civilizations: list[int] = []
    for _ in PLAYERS:
        civilization, _type, length = struct.unpack_from("<3i", content, at)
        at += 12
        if at + length > len(content):
            raise struct.error
        civilizations.append(civilization)
        at += length
    return Start(seed, difficulty, limit, tuple(civilizations), mark), at


def _after_units(content: bytes, at: int) -> int:
    at += 4  # the player
    while struct.unpack_from("<i", content, at) != (-1,):
        at += 8
    return at + 4


def _text(content: bytes, at: int) -> tuple[str, int]:
    (length,) = struct.unpack_from("<i", content, at)
    end = at + 4 + length
    if end > len(content):
        raise struct.error
    return content[at + 4 : end].decode(errors="replace"), end


def _record(content: bytes, at: int, second: int, milliseconds: int) -> tuple[Record, int]:
    """Each value has its kind in front, so that a test can write what it wants."""
    name, at = _text(content, at)
    values: list[Value] = []
    while kind := struct.unpack_from("<i", content, at)[0]:
        at += 4
        if kind == _WHOLE:
            values.append(struct.unpack_from("<i", content, at)[0])
            at += 4
        elif kind == _FRACTION:
            values.append(struct.unpack_from("<f", content, at)[0])
            at += 4
        elif kind == _TEXT:
            text, at = _text(content, at)
            values.append(text)
        elif kind == _PLACE:
            values.append(struct.unpack_from("<3f", content, at))
            at += 12
        elif kind == _NUMBERS:
            (count,) = struct.unpack_from("<i", content, at)
            values.append(struct.unpack_from(f"<{count}f", content, at + 4))
            at += 4 + 4 * count
        else:
            raise StateError(f"There is no value of kind {kind}. It stands at byte {at - 4} of the state file.")
    return Record(second, milliseconds, name, tuple(values)), at + 4


def read(content: bytes) -> State:
    """Read a file of the script. A last record that is only half written is left out.

    Raises:
        StateError: The file has something that we do not know.
    """
    at, start, seconds = 0, None, list[int]()
    records: list[Record] = []
    in_game, victor, limit_reached, cut = (True, True), 0, False, False
    while at < len(content):
        try:
            kind, second, milliseconds, leader = cast("tuple[int, ...]", _HEAD.unpack_from(content, at))
            body = at + _HEAD.size
            if kind == START:
                start, at = _start(content, body)
            elif kind in (STATE, ALL):
                playing = [_PLAYER.unpack_from(content, body + place)[0] != 0 for place in (0, _PLAYER.size)]
                at = body + 2 * _PLAYER.size
                if kind == ALL:
                    _ = _MORE.unpack_from(content, at + _MORE.size)
                    at += 2 * _MORE.size
                seconds.append(second)
                in_game, victor = (playing[0], playing[1]), leader
            elif kind == UNITS:
                at = _after_units(content, body)
            elif kind == LIMIT:
                at, limit_reached = body, True
            elif kind == RECORD:
                record, at = _record(content, body, second, milliseconds)
                records.append(record)
            else:
                raise StateError(f"There is no record of kind {kind}. It stands at byte {at} of the state file.")
        except struct.error:
            cut = True
            break
    return State(start, seconds, in_game, victor, limit_reached, cut, tuple(records))
