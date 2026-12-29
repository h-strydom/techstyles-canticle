"""Reads what the game wrote. A stage counts only when it was closed, so a match cut short gives nothing of it."""

import struct
from typing import cast

from crucible.bench.reading import MAGIC, VERSION

_HEAD = struct.Struct("<3i")
_RECORD = struct.Struct("<iif")
_END_OF_STAGE = -1

type Values = dict[tuple[int, int], float]  # By line and stage.


class UnreadableError(Exception):
    """The file is not the report of this match."""


def read(content: bytes, mark: int) -> Values:
    """Give the values of all closed stages.

    Raises:
        UnreadableError: the file is too short, or of another match.
    """
    if len(content) < _HEAD.size or _HEAD.unpack_from(content) != (MAGIC, VERSION, mark):
        raise UnreadableError("This is not the result of this match.")
    found: Values = {}
    open_stage: Values = {}
    for start in range(_HEAD.size, len(content) - _RECORD.size + 1, _RECORD.size):
        line, stage, value = cast("tuple[int, int, float]", _RECORD.unpack_from(content, start))
        if line == _END_OF_STAGE:
            found |= {key: each for key, each in open_stage.items() if key[1] == stage}
            open_stage = {}
        else:
            open_stage[line, stage] = value
    return found
