"""Turns the narrator's MP3 files into sounds that Return of Rome plays.

The game plays a sound of a mod only as a .wem file, and plain samples of 16 bits are enough (research/old-findings.md,
fact 11). The header is the one of the owner's older tools, which the game played.
"""

import math
import struct
from array import array
from pathlib import Path
from typing import cast

import miniaudio  # pyright: ignore[reportMissingTypeStubs] it does not say that it has types

from ror_missions.cursor import UnreadableError

RATE, CHANNELS, SAMPLE_BYTES = 22050, 1, 2  # Enough for one voice, at 2.6 MB for each minute.
LOWEST, GAP = 330, 1 / 3  # The first tone of `tones` in Hz, and the silent seconds before each tone.
WITH_EXTENSION, EXTENSION, FRONT_CENTRE = 0xFFFE, 6, 0x4


def _wem(samples: bytes) -> bytes:
    a_second = RATE * CHANNELS * SAMPLE_BYTES
    form = struct.pack("<HHIIHH", WITH_EXTENSION, CHANNELS, RATE, a_second, CHANNELS * SAMPLE_BYTES, 8 * SAMPLE_BYTES)
    form += struct.pack("<HHI", EXTENSION, 8 * SAMPLE_BYTES, FRONT_CENTRE)
    parts = b"".join(name + struct.pack("<I", len(part)) + part for name, part in ((b"fmt ", form), (b"data", samples)))
    return b"RIFF" + struct.pack("<I", 4 + len(parts)) + b"WAVE" + parts


def voice(path: Path) -> bytes:
    """Return the sound of an MP3 file in the form of the game.

    Raises:
        UnreadableError: the file is no sound that we can read.
    """
    try:
        sound = miniaudio.decode(path.read_bytes(), nchannels=CHANNELS, sample_rate=RATE)
    except miniaudio.DecodeError as problem:
        raise UnreadableError(f"{path.name} is no sound that we can read.") from problem
    samples = cast("array[int]", sound.samples)
    return _wem(samples.tobytes())


def seconds(path: Path) -> float:
    """Return how long an MP3 file sounds."""
    return miniaudio.mp3_get_info(path.read_bytes()).duration


def silence(seconds: int) -> bytes:
    """Return a sound of the game in which nobody speaks."""
    return _wem(bytes(RATE * CHANNELS * SAMPLE_BYTES * seconds))


def pitch(tone: int) -> float:
    """Return the frequency of a tone of `tones`, counted from 0: each is a whole tone above the one before."""
    return LOWEST * 2 ** (tone / 6)


def tones(seconds: int, each: int) -> bytes:
    """Return a sound that goes up a whole tone every `each` seconds, with a short gap before each tone."""
    samples = array("h")
    for number in range(seconds * RATE):
        tone, into = divmod(number, each * RATE)
        loud = 0 if into < GAP * RATE else 8000
        samples.append(round(loud * math.sin(2 * math.pi * pitch(tone) * number / RATE)))
    return _wem(samples.tobytes())
