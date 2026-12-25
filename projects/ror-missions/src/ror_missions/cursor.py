"""Reads the values of an AoE1 DE file one after another."""

import struct
from typing import cast

# A text starts with these two bytes. Its length in two bytes follows, and then the text.
TEXT_MARK = b"\x60\x0a"


class UnreadableError(Exception):
    """The file is damaged, or has a form that we do not know. The message holds nothing from inside the file."""


class Cursor:
    """A place in the bytes of a file, which moves forward with each value."""

    def __init__(self, content: bytes) -> None:
        self._content: bytes = content
        self.place: int = 0

    def skip(self, length: int) -> None:
        """Step over bytes without looking at them."""
        if not 0 <= length <= len(self._content) - self.place:
            raise UnreadableError(f"The file ends too early: {length} bytes are missing at place {self.place}.")
        self.place += length

    def take(self, length: int) -> bytes:
        start = self.place
        self.skip(length)
        return self._content[start : self.place]

    def _values(self, form: str) -> tuple[object, ...]:
        return struct.unpack(f"<{form}", self.take(struct.calcsize(f"<{form}")))

    def numbers(self, kind: str, count: int) -> tuple[int, ...]:
        """Read whole numbers. The kind is a letter of `struct`: B and H are short, i and I have 4 bytes, Q has 8."""
        return cast("tuple[int, ...]", self._values(f"{count}{kind}"))

    def number(self, kind: str) -> int:
        (value,) = self.numbers(kind, 1)
        return value

    def fractions(self, count: int) -> tuple[float, ...]:
        return cast("tuple[float, ...]", self._values(f"{count}f"))

    def expect(self, wanted: bytes, name: str) -> None:
        place = self.place
        if self.take(len(wanted)) != wanted:
            raise UnreadableError(f"There is no {name} at place {place}.")

    def skip_short(self) -> None:
        """Step over bytes that have their length in two bytes in front."""
        self.skip(self.number("H"))

    def text(self) -> str:
        self.expect(TEXT_MARK, "text")
        return self.take(self.number("H")).decode(errors="replace")

    def skip_text(self) -> None:
        self.expect(TEXT_MARK, "text")
        self.skip_short()

    def end(self) -> None:
        left = len(self._content) - self.place
        if left:
            raise UnreadableError(f"{left} bytes are left after the last value that we know.")
