"""Turns a voice of the repository into the form of the game, and reads it back."""

import array
import struct
from pathlib import Path

import pytest

from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT
from ror_missions.voices import voice


def test_a_voice_becomes_plain_samples() -> None:
    sound = voice(KEPT / "voices" / "70510.mp3")
    assert (sound[:4], sound[8:16]) == (b"RIFF", b"WAVEfmt ")
    assert struct.unpack_from("<I", sound, 4) == (len(sound) - 8,)
    # The form, one channel, 22050 samples a second, bytes a second, bytes and bits for each sample.
    assert struct.unpack_from("<IHHIIHH", sound, 16) == (24, 0xFFFE, 1, 22050, 44100, 2, 16)
    assert sound[44:48] == b"data"
    (size,) = struct.unpack_from("<I", sound, 48)
    samples = array.array("h", sound[52:])
    assert size == len(sound) - 52
    assert len(samples) / 22050 == pytest.approx(37.1, abs=0.1)
    assert max(samples) > 10000


def test_refuses_what_is_no_sound(tmp_path: Path) -> None:
    path = tmp_path / "1.mp3"
    _ = path.write_bytes(b"no sound at all")
    with pytest.raises(UnreadableError, match=r"1\.mp3 is no sound"):
        _ = voice(path)
