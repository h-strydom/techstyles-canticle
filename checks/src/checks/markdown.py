"""Reading headings, links and code from Markdown."""

import re
from collections.abc import Iterator
from dataclasses import dataclass

FENCE = re.compile(r"\s*(```|~~~)")
HEADING = re.compile(r"#{1,6}\s+(?P<title>.+?)\s*#*$")
LINK = re.compile(r"\[(?P<text>(?:[^\[\]]|\[[^\]]*\])*)\]\((?P<target>[^()\s]*(?:\([^()\s]*\))?[^()\s]*)[^()]*\)")


@dataclass(frozen=True)
class Link:
    """A link and the line that it stands on."""

    line: int
    text: str
    target: str


def _lines(text: str) -> Iterator[tuple[int, str]]:
    """Give the lines outside code blocks."""
    inside = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            inside = not inside
        elif not inside:
            yield number, line


def links(text: str) -> Iterator[Link]:
    """Give each link outside code."""
    for number, line in _lines(text):
        for match in LINK.finditer(re.sub(r"(?<!\[)`[^`]*`(?!\])", "", line)):
            yield Link(number, match["text"], match["target"])


def anchors(text: str) -> set[str]:
    """Return the names that GitHub gives to the headings."""
    found: set[str] = set()
    for _, line in _lines(text):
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
