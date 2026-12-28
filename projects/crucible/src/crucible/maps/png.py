"""Writes a picture as a PNG file, so that looking at maps needs no library."""

import struct
import zlib
from pathlib import Path
from typing import final

Colour = tuple[int, int, int]


@final
class Picture:
    """A picture of one colour that can be painted on."""

    def __init__(self, width: int, height: int, colour: Colour) -> None:
        """Make an empty picture."""
        self.width, self.height = width, height
        self.pixels: bytearray = bytearray(bytes(colour) * (width * height))

    def box(self, x: int, y: int, width: int, height: int, colour: Colour) -> None:
        """Paint a rectangle. What lies outside the picture is left out."""
        left, right = max(0, x), min(self.width, x + width)
        if right <= left:
            return
        row = bytes(colour) * (right - left)
        for line in range(max(0, y), min(self.height, y + height)):
            start = (line * self.width + left) * 3
            self.pixels[start : start + len(row)] = row

    def save(self, path: Path) -> None:
        """Write the file."""
        step = self.width * 3
        rows = b"".join(b"\0" + bytes(self.pixels[y * step : (y + 1) * step]) for y in range(self.height))

        def chunk(name: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

        head = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        _ = path.write_bytes(
            b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b"")
        )
