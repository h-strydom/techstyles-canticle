"""Compares small parts of the screen with references.

References show the game's own screens, so they are game art (BOR-5). They stay outside git, and `matches learn` makes
them. Only the places on the screen are here, in screens.json.
"""

import itertools
import json
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from PIL import Image, ImageChops

type Box = tuple[int, int, int, int]

_DIFFERENT = 48  # in one colour of 256: more than the small changes of light on the screen
_LETTER = 90  # a pixel with less green than this is part of a dark or red letter
_SAME_TEXT = 0.005  # the part of the pixels that may differ when a field is drawn again at the same place
_LIKE_TEXT = 0.3  # the same between a field and its list, where the letters fall between other pixels
_SIZE_DIFFERS = 2
_BLACK = 24
_GOLD = 60
_CROWN_PIXELS = 25


class Place(TypedDict):
    """One part of the screen: where it is, and which part of its pixels may differ."""

    box: list[int]
    differs: float
    part_of: NotRequired[str]


class Screens(TypedDict):
    """The layout of screens.json, for a window of 1920 by 1080."""

    screens: dict[str, Place]
    fields: dict[str, list[int]]
    winners: list[list[int]]
    buttons: dict[str, list[int]]


LAYOUT = cast("Screens", json.loads((files("matches") / "screens.json").read_text(encoding="utf-8")))


SCREENS = tuple(name for name, about in LAYOUT["screens"].items() if "part_of" not in about)


class MissingReferenceError(Exception):
    """A reference was not made yet."""


def _box(numbers: list[int]) -> Box:
    left, top, right, bottom = numbers
    return left, top, right, bottom


def _kind(field: str) -> str:
    """Both places for a player share their references."""
    return field.rstrip("-0123456789")


def is_black(picture: Image.Image) -> bool:
    """Say whether nothing is drawn."""
    return max(high for _low, high in cast("tuple[tuple[int, int], ...]", picture.getextrema())) < _BLACK


def part_that_differs(first: Image.Image, second: Image.Image) -> float:
    """Return the part of the pixels that are clearly different, from 0 to 1."""
    if first.size != second.size:
        return 1.0
    red, green, blue = ImageChops.difference(first, second).split()
    most = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return sum(most.histogram()[_DIFFERENT:]) / (most.width * most.height)


def winner_on_page(picture: Image.Image) -> int | None:
    """Find the crown on the page with the statistics. None when not exactly one player has it.

    Its place depends on the length of the names, so the whole row between the name and the numbers is searched.
    """
    crowned: list[int] = []
    for number, numbers in enumerate(LAYOUT["winners"], start=1):
        red, green, blue = picture.crop(_box(numbers)).split()
        # Gold has much more red and green than blue. The ribbon and the flags have little green, and paper more blue.
        gold = ImageChops.subtract(ImageChops.darker(red, green), blue)
        if sum(gold.histogram()[_GOLD:]) > _CROWN_PIXELS:
            crowned.append(number)
    return crowned[0] if len(crowned) == 1 else None


def _ink(picture: Image.Image) -> Image.Image:
    table = [255] * _LETTER + [0] * (256 - _LETTER)
    return picture.getchannel("G").point(table)  # pyright: ignore[reportUnknownMemberType] Pillow names no type for it


def letters(picture: Image.Image) -> Image.Image:
    """Return only the letters, as white on black, cut to their edges. They are dark or red on light paper."""
    ink = _ink(picture)
    return ink.crop(ink.getbbox() or (0, 0, 1, 1))


def _letters_that_differ(first: Image.Image, second: Image.Image) -> float:
    """Return the part of the pixels that differ between two words, at the best of nine places."""
    width, height = max(first.width, second.width) + 2, max(first.height, second.height) + 2
    if max(abs(first.width - second.width), abs(first.height - second.height)) > _SIZE_DIFFERS:
        return 1.0
    fixed = Image.new("L", (width, height))
    fixed.paste(first, (1, 1))
    counts: list[int] = []
    for place in itertools.product(range(3), range(3)):
        moved = Image.new("L", (width, height))
        moved.paste(second, place)
        counts.append(ImageChops.difference(fixed, moved).histogram()[255])
    return min(counts) / (width * height)


def _lines(picture: Image.Image) -> Iterator[tuple[int, int]]:
    """Give the top and the bottom of each line of letters."""
    ink = _ink(picture)
    top = None
    for y in range(ink.height + 1):
        filled = y < ink.height and ink.crop((0, y, ink.width, y + 1)).getbbox() is not None
        if filled and top is None:
            top = y
        elif not filled and top is not None:
            yield top, y
            top = None


@dataclass(frozen=True)
class References:
    """The folder with the references."""

    folder: Path
    _loaded: dict[Path, Image.Image] = field(default_factory=dict, init=False, repr=False, compare=False)

    def _path(self, name: str) -> Path:
        return self.folder / f"{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}.png"

    def _load(self, name: str) -> Image.Image:
        """Read a reference once. A new one is noticed only when `learn` of this object makes it."""
        path = self._path(name)
        if path in self._loaded:
            return self._loaded[path]
        if not path.is_file():
            raise MissingReferenceError(f'There is no reference for "{name}". Bring it on the screen: matches learn')
        with Image.open(path) as picture:
            self._loaded[path] = picture.convert("RGB")
        return self._loaded[path]

    def learn(self, name: str, picture: Image.Image) -> Path:
        """Store the part of the picture that belongs to a screen, or to a field and its text (`slot-1=AI`)."""
        field, _, text = name.partition("=")
        if (field if text else name) not in (LAYOUT["fields"] if text else LAYOUT["screens"]):
            raise MissingReferenceError(f'There is no part with the name "{name}" in screens.json.')
        box = LAYOUT["fields"][field] if text else LAYOUT["screens"][name]["box"]
        path = self._path(f"{_kind(field)} {text}" if text else name)
        path.parent.mkdir(parents=True, exist_ok=True)
        picture.crop(_box(box)).save(path)
        _ = self._loaded.pop(path, None)
        return path

    def screen(self, picture: Image.Image) -> str | None:
        """Name the screen, or None when it is not one that we know."""
        return next((name for name in SCREENS if self.shows(picture, name)), None)

    def shows(self, picture: Image.Image, name: str) -> bool:
        """Say whether the picture has the part with this name."""
        about = LAYOUT["screens"][name]
        found = picture.crop(_box(about["box"]))
        return part_that_differs(found, self._load(name)) <= about["differs"]

    def says(self, picture: Image.Image, field: str, text: str) -> bool:
        """Say whether a field shows this text."""
        found = picture.crop(_box(LAYOUT["fields"][field]))
        return _letters_that_differ(letters(found), letters(self._load(f"{_kind(field)} {text}"))) <= _SAME_TEXT

    def line_in_list(self, picture: Image.Image, field: str, text: str) -> tuple[int, int] | None:
        """Find a text in the list that is open under a field, and return where to click."""
        left, _top, right, bottom = LAYOUT["fields"][field]
        wanted = letters(self._load(f"{_kind(field)} {text}"))
        below = picture.crop((left, bottom, right, min(bottom + 700, picture.height)))
        best, place = _LIKE_TEXT, None
        for top, end in _lines(below):
            differs = _letters_that_differ(letters(below.crop((0, top, below.width, end))), wanted)
            if differs < best:
                best, place = differs, (left + 20, bottom + (top + end) // 2)
        return place
