"""Splits a long text into slides, and gives each slide its time of the narrator's voice (texts.md).

A slide ends at the end of a paragraph where that is possible, else at the end of a line or of a sentence. No word
and no line break within a slide is changed. One voice runs over all slides of an intro, and the game turns a slide
after its `Duration` (EXP-20261226-01). A slide turns no earlier than the voice's share of its narrated words ends,
and no earlier than all its letters have appeared and can be read.

The voice does not read a whole intro: only the story, not the place, the goals or the help on how to play.
narrated.json names the lines that it reads, counted from 0 without the blank ones. They were found by letting a
speech recognition on our own computer write down each voice. Nobody has listened to check them.
"""

import json
import re
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from itertools import accumulate, pairwise
from math import ceil
from typing import cast

from ror_missions.cursor import UnreadableError

LIMIT = 800  # Letters on a slide, line breaks counted.
APPEARS_A_SECOND, READ_A_SECOND = 30, 20  # Letters. The first was seen in the game, the second is our choice.
# What it costs to end a slide: at a paragraph, at a line, between two sentences.
_PARAGRAPH, _LINE, _SENTENCE = 0, 1, 2
_SENTENCE_END = re.compile(r"(?:(?<=[.!?])|(?<=[.!?][\"”\u2019)]))[ \t]+")


@dataclass(frozen=True)
class Page:
    """The text of one slide, and how many of its words the narrator reads."""

    text: str
    words: int


@dataclass(frozen=True)
class _Piece:
    """A sentence, or a line that is one."""

    start: int
    end: int
    words: int  # Of those that are read.
    cost: int | None  # Of ending a slide behind it, or None where none may end.


@cache
def _all_narrated() -> dict[str, list[int]]:
    content = files("ror_missions").joinpath("narrated.json").read_text(encoding="utf-8")
    return cast("dict[str, list[int]]", json.loads(content))


def narrated(mission: str) -> frozenset[int]:
    """Give the lines of the intro that the voice reads."""
    return frozenset(_all_narrated()[mission])


def lines_of(text: str) -> list[str]:
    """Give the lines of a text without the blank ones."""
    return [line for line in text.split("\n") if line.strip()]


def _heads(line: str) -> bool:
    """Tell whether a line belongs to what follows it."""
    return line.isupper() or line.rstrip().endswith(":")


def _cuts(line: str) -> list[tuple[int, int]]:
    """Give where each sentence of a line begins and ends."""
    breaks = [(match.start(), match.end()) for match in _SENTENCE_END.finditer(line)]
    starts, ends = [0, *(end for _, end in breaks)], [*(start for start, _ in breaks), len(line.rstrip())]
    return list(zip(starts, ends, strict=True))


def _pieces(text: str, read: frozenset[int]) -> list[_Piece]:
    pieces: list[_Piece] = []
    offset, number = 0, 0
    for line in text.split("\n"):
        if line.strip():
            cuts = _cuts(line)
            for place, (start, end) in enumerate(cuts):
                words = len(line[start:end].split()) if number in read else 0
                last = place == len(cuts) - 1
                cost = (None if _heads(line) else _LINE) if last else _SENTENCE
                pieces.append(_Piece(offset + start, offset + end, words, cost))
            number += 1
        elif pieces and pieces[-1].cost is not None:
            pieces[-1] = _Piece(pieces[-1].start, pieces[-1].end, pieces[-1].words, _PARAGRAPH)
        offset += len(line) + 1
    return pieces


def pages(text: str, read: frozenset[int], limit: int = LIMIT) -> list[Page]:
    """Split a text into the fewest slides that end in the best places, as even as they can be.

    The first slide holds words that the voice reads, when it reads any.

    Raises:
        UnreadableError: a sentence is longer than a slide.
    """
    pieces = _pieces(text, read)
    # For the pieces up to each place: the cost, and where the last slide begins.
    best: list[tuple[tuple[int, int, int], int] | None] = [((0, 0, 0), 0)]
    spoken = [0, *accumulate(piece.words for piece in pieces)]
    for end in range(1, len(pieces) + 1):
        last = pieces[end - 1]
        found: list[tuple[tuple[int, int, int], int]] = []
        cost = 0 if end == len(pieces) else last.cost
        for start in range(end - 1, -1, -1):
            length = last.end - pieces[start].start
            if length > limit:
                break
            before = best[start]
            if cost is None or before is None or (start == 0 and spoken[-1] and not spoken[end]):
                continue
            breaks, count, uneven = before[0]
            found.append(((breaks + cost, count + 1, uneven + (limit - length) ** 2), start))
        best.append(min(found) if found else None)
    made: list[Page] = []
    end = len(pieces)
    while end:
        if (chosen := best[end]) is None:
            raise UnreadableError(f"A sentence is longer than the {limit} letters of a slide.")
        start = chosen[1]
        made.append(Page(text[pieces[start].start : pieces[end - 1].end], spoken[end] - spoken[start]))
        end = start
    return made[::-1]


def shares(made: list[Page], length: float) -> list[int]:
    """Give each slide its whole seconds of a voice, so that they add up to the voice's length."""
    total = sum(page.words for page in made)
    if not total:
        return [0 for _ in made]
    marks = [0, *(round(round(length) * done / total) for done in accumulate(page.words for page in made))]
    return [after - before for before, after in pairwise(marks)]


def turns(made: list[Page], length: float) -> list[int]:
    """Give the seconds of each slide that turns by itself. Those are the slides before the last narrated one."""
    last = max((number for number, page in enumerate(made) if page.words), default=0)
    times: list[int] = []
    for page, mark in zip(made[:last], accumulate(shares(made, length)), strict=False):
        least = ceil(len(page.text) / APPEARS_A_SECOND + len(page.text) / READ_A_SECOND)
        times.append(max(least, mark - sum(times)))
    return times
