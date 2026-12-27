"""Reads the pictures of AoE1 DE's screens: SLP files of version 4 with four bytes for each point.

The form comes from the owner's older converter, which found it in the campaign pictures of the game. Only the kind of
picture that the screens use is read here. Units have palettes and colours of players: `figures.py` reads those.
"""

import struct
from collections.abc import Iterator
from typing import Protocol, cast

import lz4.block  # pyright: ignore[reportMissingTypeStubs] it has none
from PIL import Image

from ror_missions.cursor import UnreadableError

PACKED, PLAIN = b"4.2P", b"4.0X"
POINT = 4  # Bytes: blue, green, red and how solid it is.
ENTRY = "<IIIIiiii"
ENTRY_SIZE = 32
EMPTY_ROW = 0x8000
FULL_COLOUR = 7  # The low bits of a frame with four bytes for each point.
END, OWN_ALPHA = 0x0F, 0x9E


class _Unpack(Protocol):
    def __call__(self, content: bytes, *, uncompressed_size: int) -> bytes: ...


def _numbers(form: str, raw: bytes, place: int) -> tuple[int, ...]:
    return cast("tuple[int, ...]", struct.unpack_from(form, raw, place))


def unpacked(content: bytes) -> bytes:
    if content.startswith(PACKED):
        (size,) = _numbers("<I", content, 4)
        unpack = cast("_Unpack", lz4.block.decompress)
        return unpack(content[8:], uncompressed_size=size)
    if content.startswith(PLAIN):
        return content
    raise UnreadableError("This is no picture file of version 4.")


def _runs(raw: bytes, place: int) -> Iterator[tuple[int, bytes]]:
    """Give the parts of a row: how many points, and their bytes, or nothing where the row is empty."""
    while (order := raw[place]) != END:
        place += 1
        low = order & 0x0F
        if order == OWN_ALPHA:
            many, place = raw[place], place + 1
        elif low in (2, 3):
            many, place = ((order & 0xF0) << 4) + raw[place], place + 1
        elif low == 7:  # noqa: PLR2004 the number of the order for one colour many times
            many = order >> 4
        elif order & 3 in (0, 1):
            many = order >> 2
        else:
            raise UnreadableError(f"The picture holds the order {order:#x}, which we do not know.")
        if not many:
            many, place = raw[place], place + 1
        if low == 7:  # noqa: PLR2004 as above
            yield many, raw[place : place + POINT] * many
            place += POINT
        elif order != OWN_ALPHA and (low == 3 or order & 3 == 1):  # noqa: PLR2004 the numbers of the orders to skip
            yield many, b""
        else:
            yield many, raw[place : place + many * POINT]
            place += many * POINT


class Sprites:
    """The pictures of one file."""

    def __init__(self, content: bytes) -> None:
        self._raw: bytes = unpacked(content)
        self.count: int = _numbers("<H", self._raw, 4)[0]
        self._table: int = _numbers("<I", self._raw, 16)[0]

    def picture(self, number: int) -> Image.Image:
        """Return a picture, counted from 0.

        Raises:
            UnreadableError: it has another form than the pictures of the screens.
        """
        if not 0 <= number < self.count:
            raise UnreadableError(f"There is no picture {number}, only {self.count}.")
        orders, outline, _, form, width, height, _, _ = _numbers(ENTRY, self._raw, self._table + ENTRY_SIZE * number)
        if form & 7 != FULL_COLOUR:
            raise UnreadableError(f"Picture {number} has a palette, and we read only pictures in full colour.")
        rows = bytearray(width * height * POINT)
        for row in range(height):
            left, right = _numbers("<HH", self._raw, outline + 4 * row)
            if EMPTY_ROW in (left, right):
                continue
            (start,) = _numbers("<I", self._raw, orders + 4 * row)
            place = (row * width + left) * POINT
            for many, points in _runs(self._raw, start):
                rows[place : place + len(points)] = points
                place += many * POINT
        blue, green, red, solid = Image.frombytes("RGBA", (width, height), bytes(rows)).split()
        return Image.merge("RGBA", (red, green, blue, solid))
