"""Reading TypeScript and CSS well enough to tell comments and strings from code."""

import re
from collections.abc import Iterator
from dataclasses import dataclass

SCRIPTS = (".ts", ".tsx")
STYLES = (".css",)

# A quote without its end on the same line is not a string: it is an apostrophe in the text of a page.
SCRIPT_PIECE = re.compile(
    r"""(?P<string>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)"""
    + r"""|(?P<comment>//[^\n]*|/\*.*?\*/)""",
    re.DOTALL,
)
STYLE_PIECE = re.compile(
    r"""(?P<string>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(?P<comment>/\*.*?\*/)""",
    re.DOTALL,
)


@dataclass(frozen=True)
class Piece:
    """A string or a comment, with the line on which it starts."""

    kind: str
    line: int
    text: str


def pieces(path: str, text: str) -> Iterator[Piece]:
    """Give each string and comment of a file."""
    pattern = STYLE_PIECE if path.endswith(STYLES) else SCRIPT_PIECE
    for match in pattern.finditer(text):
        yield Piece(match.lastgroup or "", text.count("\n", 0, match.start()) + 1, match[0])


def without_comments(path: str, text: str) -> str:
    """Return the code with its comments taken out, and every line in its place."""
    pattern = STYLE_PIECE if path.endswith(STYLES) else SCRIPT_PIECE
    return pattern.sub(lambda match: "\n" * match[0].count("\n") if match["comment"] else match[0], text)


def line_of(text: str, position: int) -> int:
    """Say on which line a position stands."""
    return text.count("\n", 0, position) + 1
