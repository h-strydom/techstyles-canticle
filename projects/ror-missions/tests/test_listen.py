"""Judges made-up recordings of the show of three slides."""

import math
import wave
from array import array
from collections.abc import Callable
from pathlib import Path

import pytest

from ror_missions.command import main
from ror_missions.voices import GAP, pitch
from ror_missions.wording.listen import AGAIN, GOES_ON, STOPS, UNDECIDED

RATE, BEFORE, LEFT = 8000, 1.0, 31.0  # The sound starts a second into the recording, and the show lasts 30 seconds.
TIMES = ["11", "21", str(LEFT)]


def _record(path: Path, played: Callable[[float], float | None], *, click: bool = False) -> Path:
    """Write two channels. `played` says for a time of the show how far the sound is then, or that it is silent.

    A click is 50 milliseconds of a higher tone before the show.
    """
    samples = array("h")
    for place in range(int((LEFT + 1) * RATE)):
        time = place / RATE - BEFORE
        sound = played(time) if 0 <= time < LEFT - BEFORE else None
        value = 0
        if sound is not None and sound % 4 >= GAP:
            value = round(8000 * math.sin(2 * math.pi * pitch(int(sound // 4)) * place / RATE))
        if click and 0.2 <= place / RATE < 0.25:
            value = round(8000 * math.sin(2 * math.pi * pitch(5) * place / RATE))
        samples.extend((value, value))
    with wave.open(str(path), "wb") as made:
        made.setnchannels(2)
        made.setsampwidth(2)
        made.setframerate(RATE)
        made.writeframes(samples.tobytes())
    return path


def _on(time: float) -> float | None:
    return time


def _again(time: float) -> float | None:
    return time % 10


def _stopped(time: float) -> float | None:
    return time if time < 10 else None


def _late(time: float) -> float | None:
    return time if time > 12 else None


def _silent(_: float) -> float | None:
    return None


@pytest.mark.parametrize(
    ("outcome", "played"), [(GOES_ON, _on), (AGAIN, _again), (STOPS, _stopped), (UNDECIDED, _late)]
)
def test_says_what_the_sound_did(
    outcome: str, played: Callable[[float], float | None], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _record(tmp_path / "show.wav", played)
    assert main(["listen", str(path), *TIMES]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == f"the sound {outcome}"


def test_a_short_sound_before_the_show_does_not_start_it(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["listen", str(_record(tmp_path / "show.wav", _on, click=True)), *TIMES]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == f"the sound {GOES_ON}"


def test_says_whether_a_recording_holds_sound(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["listen", str(_record(tmp_path / "silent.wav", _silent))]) == 0
    assert "loudest sample: 0 of" in capsys.readouterr().out


def test_refuses_what_it_cannot_judge(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    other = tmp_path / "other.wav"
    _ = other.write_bytes(b"not a recording")
    assert main(["listen", str(other)]) == 2
    assert main(["listen", str(_record(tmp_path / "silent.wav", _silent)), "5"]) == 2
    assert "three rising times" in capsys.readouterr().err
