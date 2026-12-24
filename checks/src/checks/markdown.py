"""Reading headings, links and code from Markdown."""

import re
from collections.abc import Iterator
from dataclasses import dataclass

FENCE = re.compile(r"\s*(```|~~~)")
HEADING = re.compile(r"#{1,6}\s+(?P<title>.+?)\s*#*$")
LINK = re.compile(r"\[(?P<text>(?:[^\[\]]|\[[^\]]*\])*)\]\((?P<target>[^()\s]*(?:\([^()\s]*\))?[^()\s]*)[^()]*\)")
CODE = re.compile(r"`+([^`]+)`+")


@dataclass(frozen=True)
class Link:
    """A link and the line that it stands on."""

    line: int
    text: str
    target: str


def _lines(text: str, *, fenced: bool) -> Iterator[tuple[int, str]]:
    """Give the lines inside code blocks, or the lines outside them."""
    inside = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            inside = not inside
        elif inside == fenced:
            yield number, line


def prose(text: str) -> Iterator[tuple[int, str]]:
    """Give each line of normal text, without the code in it."""
    for number, line in _lines(text, fenced=False):
        yield number, CODE.sub("", line)


def code(text: str) -> Iterator[tuple[int, str]]:
    """Give each piece of code: the lines of code blocks, and code inside a sentence."""
    yield from _lines(text, fenced=True)
    for number, line in _lines(text, fenced=False):
        for piece in CODE.finditer(line):
            yield number, piece[1]


def links(text: str) -> Iterator[Link]:
    """Give each link outside code."""
    for number, line in _lines(text, fenced=False):
        for match in LINK.finditer(re.sub(r"(?<!\[)`[^`]*`(?!\])", "", line)):
            yield Link(number, match["text"], match["target"])


def anchors(text: str) -> set[str]:
    """Return the names that GitHub gives to the headings."""
    found: set[str] = set()
    for _, line in _lines(text, fenced=False):
        match = HEADING.match(line)
        if match is None:
            continue
        title = LINK.sub(lambda link: link["text"], match["title"])
        name = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        repeated = 1
        unique = name
        while unique in found:
            unique = f"{name}-{repeated}"
            repeated += 1
        found.add(unique)
    return found
