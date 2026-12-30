"""The campaign bank in `profile/Player.nfp`: what the triggers "Store Key Value" of a campaign keep.

The whole file is one raw deflate stream. In it, all little-endian: the number 123456 (u64), a count (u32), and for each
record the length of its name (u64), the name `PKEY:<campaign>:<key>`, and the value (i64). No length or checksum
elsewhere covers the list, so it can be shorter or longer. The rest of the file holds settings and progress, and is
carried over byte for byte. Worked out from a real profile by the owner's earlier tools.
"""

import struct
import zlib
from dataclasses import dataclass

MARK = b"PKEY:"
BEFORE = struct.pack("<Q", 123456)
RAW_DEFLATE = -15


class BankError(Exception):
    """The file does not have the form that we know, so it must not be changed."""


@dataclass(frozen=True)
class Record:
    """One value that a campaign saved."""

    name: str  # PKEY:<campaign>:<key>
    value: int

    @property
    def campaign(self) -> str:
        """The name by which the game knows the campaign."""
        return self.name.split(":")[1]


@dataclass(frozen=True)
class Profile:
    """The unpacked file, taken apart around the bank."""

    head: bytes  # all before the count
    records: tuple[Record, ...]
    tail: bytes

    def packed(self) -> bytes:
        """Put the file together again, as the game reads it."""
        parts = [self.head, struct.pack("<I", len(self.records))]
        for record in self.records:
            name = record.name.encode(errors="surrogateescape")
            parts += [struct.pack("<Q", len(name)), name, struct.pack("<q", record.value)]
        packer = zlib.compressobj(9, zlib.DEFLATED, RAW_DEFLATE)
        return packer.compress(b"".join([*parts, self.tail])) + packer.flush()


def _record(raw: bytes, place: int) -> tuple[Record, int]:
    (length,) = struct.unpack_from("<Q", raw, place)
    end = place + 8 + length
    name = raw[place + 8 : end]
    if len(name) != length or not name.startswith(MARK) or b":" not in name[len(MARK) :]:
        raise BankError("A saved value does not look as expected.")
    (value,) = struct.unpack_from("<q", raw, end)
    return Record(name.decode(errors="surrogateescape"), value), end + 8


def _start(raw: bytes) -> int:
    """Return where the count stands."""
    first = raw.find(MARK)
    if first >= 0:
        count = first - 12
        if count < len(BEFORE) or raw[count - len(BEFORE) : count] != BEFORE:
            raise BankError("The list of saved values was not found.")
        return count
    # With no value saved there is no name to find, only the number and a count of nothing. Other lists look alike.
    nothing = BEFORE + bytes(4)
    if raw.count(nothing) != 1:
        raise BankError("Which list holds the saved values cannot be told.")
    return raw.index(nothing) + len(BEFORE)


def read(data: bytes) -> Profile:
    """Take the content of Player.nfp apart.

    Args:
        data: the whole file.

    Returns:
        The saved values, and the rest of the file as it is.

    Raises:
        BankError: the file has another form.
    """
    unpacker = zlib.decompressobj(RAW_DEFLATE)
    try:
        raw = unpacker.decompress(data)
        if not unpacker.eof or unpacker.unused_data:
            raise BankError("The file is not packed as expected.")
        place = _start(raw)
        (count,) = struct.unpack_from("<I", raw, place)
        head, place = raw[:place], place + 4
        records: list[Record] = []
        for _ in range(count):
            record, place = _record(raw, place)
            records.append(record)
    except (zlib.error, struct.error) as problem:
        raise BankError(f"The file cannot be read: {problem}") from problem
    if raw.find(MARK, place) >= 0:
        raise BankError("There are saved values outside the list.")
    return Profile(head, tuple(records), raw[place:])
