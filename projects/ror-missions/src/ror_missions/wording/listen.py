"""Reads a recording of the game's sound during the show of three slides, and says what the sound did.

The show has one sound that goes up a whole tone every few seconds (voices.tones). The recording is a WAV of the sound
output, and the times at which the slides changed come from a recording of the screen on the same clock.
"""

import hashlib
import math
import sys
import wave
from array import array
from collections.abc import Sequence
from itertools import pairwise
from pathlib import Path

from ror_missions.cursor import UnreadableError
from ror_missions.voices import GAP, pitch
from ror_missions.wording.slides import SOUND_SECONDS, TONE_SECONDS

WINDOW = 0.05  # Seconds.
TONES = SOUND_SECONDS // TONE_SECONDS
PURE, QUIET = 0.5, 200.0  # The share of a window that one tone must hold, and the loudness below which it is silence.
NEAR = 1.0  # Seconds around a change of slide within which a sound that stops counts as stopped by the change.
BACK = 0.5  # Seconds of the first tone that show that the sound began again.
EDGE = 0.5  # Seconds at each end of a tone in which it is not judged, for the gap and the error of the clock.
AGREE = 0.9  # The share of the judged windows that must hold the expected tone.
TIMES = 3  # When the second and third slide appeared, and when the show was left.
GOES_ON, AGAIN, STOPS, UNDECIDED = "goes on", "starts again", "stops", "undecided"

type Heard = list[int | None]  # The number of the tone in each window, or None.


def _samples(path: Path) -> tuple[array[int], int]:
    """Give the sound as one channel, and its rate."""
    try:
        with wave.open(str(path), "rb") as sound:
            channels, width, rate = sound.getnchannels(), sound.getsampwidth(), sound.getframerate()
            content = sound.readframes(sound.getnframes())
    except (wave.Error, EOFError) as problem:
        raise UnreadableError(f"{path.name} is no WAV that we can read.") from problem
    if width != array("h").itemsize:
        raise UnreadableError(f"{path.name} does not have samples of 16 bits.")
    samples = array("h", content)
    if sys.byteorder == "big":
        samples.byteswap()
    mixed = (sum(samples[place : place + channels]) // channels for place in range(0, len(samples), channels))
    return array("h", mixed), rate


def _strength(window: Sequence[int], frequency: float, rate: int) -> float:
    """Give the share of the window's energy that lies at one frequency (Goertzel)."""
    factor = 2 * math.cos(2 * math.pi * frequency / rate)
    last = before = 0.0
    for sample in window:
        last, before = sample + factor * last - before, last
    energy = sum(sample * sample for sample in window)
    return 2 * (last * last + before * before - factor * last * before) / (len(window) * energy) if energy else 0.0


def _tone(window: Sequence[int], rate: int) -> int | None:
    if math.sqrt(sum(sample * sample for sample in window) / len(window)) < QUIET:
        return None
    strengths = [_strength(window, pitch(number), rate) for number in range(TONES)]
    best = max(range(TONES), key=strengths.__getitem__)
    return best if strengths[best] >= PURE else None


def heard(path: Path) -> Heard:
    """Say which tone each window of 50 milliseconds holds.

    Raises:
        UnreadableError: the file is no WAV of 16 bits.
    """
    samples, rate = _samples(path)
    size = round(WINDOW * rate)
    return [_tone(samples[place : place + size], rate) for place in range(0, len(samples) - size + 1, size)]


def _began_again(tones: Heard, start: float, change: float, end: float) -> bool:
    """Tell whether the first tone came back after a change, when a higher one was due."""
    if change - start < TONE_SECONDS + EDGE:
        return False
    after = tones[round(change / WINDOW) : round(end / WINDOW)]
    longest = run = 0
    for tone in after:
        run = run + 1 if tone == 0 else 0
        longest = max(longest, run)
    return longest * WINDOW >= BACK


def _first(tones: Heard) -> int | None:
    """Give the window in which the show's sound starts: the first tone, held. A click before it does not count."""
    run = 0
    for place, tone in enumerate(tones):
        run = run + 1 if tone == 0 else 0
        if run * WINDOW >= BACK:
            return place - run + 1
    return None


def _climbs(tones: Heard, start: float, first: float, end: float) -> bool:
    """Tell whether each tone came at its time, from the first change of slide to the end of the show."""
    judged: list[bool] = []
    for place in range(round(first / WINDOW), min(round(end / WINDOW), len(tones))):
        number, into = divmod(place * WINDOW - start, TONE_SECONDS)
        if EDGE <= into <= TONE_SECONDS - EDGE and number < TONES:
            judged.append(tones[place] == int(number))
    return bool(judged) and sum(judged) >= AGREE * len(judged)


def judge(tones: Heard, changes: Sequence[float], end: float) -> str:
    """Say whether the sound goes on over the changes of slide, starts again or stops.

    `changes` are the times at which the second and third slide appeared, and `end` is when the show was left, all in
    seconds of the recording.
    """
    first = _first(tones[: round(end / WINDOW)])
    if first is None or first * WINDOW >= changes[0]:  # The first slide has no tone.
        return UNDECIDED
    places = [place for place in range(first, min(round(end / WINDOW), len(tones))) if tones[place] is not None]
    start = max(first * WINDOW - GAP, 0.0)  # Each tone begins with a gap.
    ends = [*changes, end]
    if any(_began_again(tones, start, change, upto) for change, upto in pairwise(ends)):
        return AGAIN
    last = (places[-1] + 1) * WINDOW
    if end - last > NEAR and any(abs(last - change) <= NEAR for change in changes):
        return STOPS
    return GOES_ON if _climbs(tones, start, changes[0], end) else UNDECIDED


def report(path: Path, times: Sequence[float]) -> list[str]:
    """Give the lines about a recording. Without times, say only whether it holds sound.

    Raises:
        UnreadableError: the file cannot be read, or the times are not those of a show.
    """
    samples, _ = _samples(path)
    lines = [
        f"SHA-256: {hashlib.sha256(path.read_bytes()).hexdigest()}",
        f"loudest sample: {max(map(abs, samples), default=0)} of 32768",
    ]
    if not times:
        return lines
    if len(times) != TIMES or list(times) != sorted(times):
        raise UnreadableError("Give three rising times: when slide 2 and slide 3 appeared, and when the show was left.")
    tones = heard(path)
    before: int | None = None
    for place, tone in enumerate(tones):
        if tone != before:
            what = "no tone" if tone is None else f"tone {tone + 1} of {TONES}, {pitch(tone):.0f} Hz"
            lines.append(f"{place * WINDOW:7.1f} s: {what}")
            before = tone
    return [*lines, f"the sound {judge(tones, times[:-1], times[-1])}"]
