"""Finding the comments in a file, so that text inside a string is not taken for one."""

import io
import re
import tokenize
from pathlib import PurePosixPath

from checks.source import SCRIPTS, STYLES, pieces

LINE_COMMENT = {
    **dict.fromkeys((".toml", ".yml", ".yaml", ".gitignore", ".gitattributes", ".editorconfig"), "#"),
    **dict.fromkeys((".lua",), "--"),
    **dict.fromkeys((".per",), ";"),
    **dict.fromkeys((".xs",), "//"),
}
BLOCK_COMMENT = {".md": re.compile(r"<!--(.*?)-->"), ".rms": re.compile(r"/\*(.*?)\*/")}


def _python_comments(text: str) -> dict[int, str]:
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError):
        return {}  # The file is broken, and ruff reports that.
    return {token.start[0]: token.string for token in tokens if token.type == tokenize.COMMENT}


def _piece_comments(path: str, text: str) -> dict[int, str]:
    found: dict[int, str] = {}
    for piece in pieces(path, text):
        if piece.kind == "comment":
            for number, line in enumerate(piece.text.split("\n"), start=piece.line):
                found[number] = line
    return found


def comments(path: str, text: str) -> dict[int, str]:
    """Return the comment on each line that has one."""
    file = PurePosixPath(path)
    ending = file.suffix or file.name
    if ending == ".py":
        return _python_comments(text)
    if ending in SCRIPTS + STYLES:
        return _piece_comments(path, text)
    lines = enumerate(text.splitlines(), start=1)
    if ending in BLOCK_COMMENT:
        found = ((number, BLOCK_COMMENT[ending].search(line)) for number, line in lines)
        return {number: match.group(0) for number, match in found if match}
    mark = LINE_COMMENT.get(ending)
    if mark is None:
        return {}
    return {number: line[line.index(mark) :] for number, line in lines if mark in line}
