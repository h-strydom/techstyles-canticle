# 0019: miniaudio reads the narrator's voices

Status: accepted
Date: 2026-12-25

## Context

The narrator of AoE1 DE reads the text before a mission, and the one after a victory. Those files are MP3, and [borrowed/aoe1-de](../../borrowed/aoe1-de/ORIGIN.md) keeps them as they are. A mod for Return of Rome plays plain samples of 16 bits and no MP3 ([old findings](../../research/old-findings.md), fact 11). So the campaign command has to read MP3, and Python cannot do that by itself.

The choice, on PyPI on 2026-12-25:

| Choice | Licence | What it brings | For us |
|---|---|---|---|
| [miniaudio](https://github.com/irmen/pyminiaudio) 1.73 | MIT | 0.3 MB on Windows, 0.7 MB on Linux, and `cffi` | Reads MP3, makes one channel of it and changes the rate, in one call |
| [soundfile](https://github.com/bastibe/python-soundfile) 0.14 | BSD, with libsndfile under the LGPL | 1 MB, `cffi`, and NumPy with 13 to 16 MB | Reads MP3. We change channel and rate ourselves. The older tools used it |
| [PyAV](https://github.com/PyAV-Org/PyAV) 19.1 | BSD, with FFmpeg | 30 MB | Can do far more than we need |
| pydub, audioread | MIT | Little | Need FFmpeg or another program for MP3 |
| FFmpeg, called as a program | LGPL or GPL | Everybody installs it by himself | One more step for the owner's PC |
| Samples in the repository | | 160 MB for 61 minutes, beside the MP3 files | No package, but far more weight |

## Decision

- `ror-missions` depends on miniaudio, and only `voices.py` uses it. Its licence fits the GPL-3.0. So do those of `cffi` (MIT-0) and `pycparser` (BSD), which come with it.
- The voices become samples only while a mod is made: one channel, 16 bits, 22050 a second. They never enter the repository in that form.

## Consequences

- Nothing has to be installed beside `uv sync`. There are finished packages for Windows and Linux.
- A mod weighs 2.6 MB for each minute of a voice, so about 10 MB for Reign of the Hittites.
- miniaudio has one main author. Its last version is from November 2026. If it stops, soundfile takes its place in one short file.
- It does not say that it has types, so that file switches off one rule of the type check.
