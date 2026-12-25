"""Reads from a recorded game who resigned, and how many orders the computer players gave to units.

The header of a recording holds text of the computer players, and other people's AIs are never opened (OPP-2). So this
reader takes only the length of the header, jumps over it, and never unpacks it. The same goes for the saved chapters
inside, which repeat the header, and for the chat.
"""

import struct
from dataclasses import dataclass

_ACTION, _TIME, _VIEW, _CHAT, _END = 1, 2, 3, 4, 6
_COMPUTER_ORDER = 10  # it names units and a target (F-0041)
_RESIGN = 11
_CHECKSUM_BYTES = 8 * 11 * 4 + 4  # 11 numbers for each of 8 players, and the time
_SETTINGS_BYTES = 32


class RecordingError(Exception):
    """The recording is not in the form that we know."""


@dataclass(frozen=True)
class Recording:
    """What the recording says. Times are milliseconds of the game."""

    resigned: tuple[tuple[int, int], ...]
    milliseconds: int
    complete: bool
    computer_orders: int = 0  # to units. Those of a script are not among them (F-0040)

    @property
    def winner(self) -> int | None:
        """The other one of two players, when one resigned. None when nobody did."""
        return 3 - self.resigned[0][0] if self.resigned else None


def _body(content: bytes) -> int:
    """Return where the operations begin."""
    header, _chapter = struct.unpack_from("<2I", content)
    # Between them stand the settings of the recording, of which nothing is needed.
    begin = header + _SETTINGS_BYTES
    if struct.unpack_from("<2I", content, begin - 4) != (0, _TIME):
        raise RecordingError("This is no recording of AoE2 DE, or one of a newer kind.")
    return begin


def _after_time(content: bytes, at: int) -> int:
    (marker,) = struct.unpack_from("<I", content, at + 4)
    if marker != 0:
        return at + 4
    (full,) = struct.unpack_from("<I", content, at + 20)
    return at + 8 + (_CHECKSUM_BYTES if full else 24)


def read(content: bytes) -> Recording:
    """Read the operations of a recording. The header stays packed.

    Raises:
        RecordingError: The recording has another form, such as after an update of the game.
    """
    resigned: list[tuple[int, int]] = []
    now = computer_orders = 0
    complete = False
    try:
        at = _body(content)
        while at < len(content):
            (kind,) = struct.unpack_from("<I", content, at)
            if kind == _ACTION:
                length, action = struct.unpack_from("<IB", content, at + 4)
                if action == _RESIGN:
                    resigned.append((content[at + 9], now))
                computer_orders += action == _COMPUTER_ORDER
                at += 8 + length + 4
            elif kind == _TIME:
                now += struct.unpack_from("<I", content, at + 4)[0]
                at = _after_time(content, at + 4)
            elif kind == _VIEW:
                at += 16
            elif kind == _CHAT:
                at += 12 + struct.unpack_from("<I", content, at + 8)[0]
            elif kind == _END:
                complete = True
                break
            elif kind > at:
                at = kind  # A saved chapter. This number is the place where it ends.
            else:
                raise RecordingError(f"There is no operation {kind}. It stands at byte {at} of the recording.")
    except struct.error:
        complete = False
    return Recording(tuple(resigned), now, complete, computer_orders)
