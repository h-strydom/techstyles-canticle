"""TST-6: the ways of vitest to switch a test off that the linter lets through.

They are read from the text, so a way that hides behind a name is not seen here. A test that then does not run is
refused by the check `tests`.
"""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.source import SCRIPT_PIECE, SCRIPTS, line_of

RULE = "TST-6"
# `only` leaves the other tests out, `fails` turns a red test green, and the others do not run it at all.
SWITCHES = "skip|skipIf|runIf|todo|fails|only"
ROOT = re.compile(r"(?<![\w.$])(?:test|it|describe|suite)(?![\w$])")
MEMBER = re.compile(r"""\s*(?:\??\.\s*(?P<name>[\w$]+)|\[\s*["'](?P<quoted>\w+)["']\s*\])""")
KEY = re.compile(rf"""\s*["']?(?P<key>{SWITCHES})["']?\s*(?::|$)""")
# Names that no other thing has, so they count after every name, such as a test made with `test.extend`.
ANYWHERE = re.compile(r"\.\s*(?P<name>skipIf|runIf|fails)\s*[(`]")
# The context that vitest gives to a running test.
CONTEXT = re.compile(r"\b(?:context|ctx)\s*\.\s*(?P<name>skip)\b|\{[^{}()]*\b(?P<taken>skip)\b[^{}()]*\}\s*\)\s*=>")
WORD = re.compile(r"\w*")
SPACE = re.compile(r"\s*")
OPENING = "([{"
CLOSING = ")]}"


def _blank(match: re.Match[str]) -> str:
    """Take out comments and the insides of strings. A lone word stays, as it can be a key."""
    piece = match[0]
    if match["string"] and WORD.fullmatch(piece[1:-1]):
        return piece
    inside = re.sub(r"[^\n]", " ", piece)
    return f"{piece[0]}{inside[1:-1]}{piece[-1]}" if match["string"] else inside


def _parts(code: str, start: int) -> tuple[list[tuple[int, str]], int]:
    """Cut what the bracket at `start` holds at its commas. Give each part with its place, and where it all ends."""
    parts: list[tuple[int, str]] = []
    depth, begin = 0, start + 1
    for place in range(start, len(code)):
        sign = code[place]
        if sign in OPENING:
            depth += 1
        elif sign in CLOSING:
            depth -= 1
        if depth == 0 or (depth == 1 and sign == ","):
            parts.append((begin, code[begin:place]))
            begin = place + 1
        if depth == 0:
            return parts, place + 1
    return parts, len(code)


def _options(code: str, arguments: list[tuple[int, str]]) -> Iterator[tuple[int, str]]:
    """Give each switch in the objects of options, which stand after the name of the test."""
    for place, argument in arguments[1:]:
        if not argument.lstrip().startswith("{"):
            continue
        for begin, entry in _parts(code, code.index("{", place))[0]:
            key = KEY.match(entry)
            if key:
                yield begin + key.start("key"), key["key"]


def _chain(code: str, place: int) -> Iterator[tuple[int, str]]:
    """Follow what comes after `test`: its members and calls, such as `.each([1])("name", ...)`."""
    while True:
        member = MEMBER.match(code, place)
        if member:
            group = "name" if member["name"] else "quoted"
            if re.fullmatch(SWITCHES, member[group]):
                yield member.start(group), member[group]
            place = member.end()
            continue
        space = SPACE.match(code, place)
        place = space.end() if space else place
        if code.startswith("(", place):
            arguments, place = _parts(code, place)
            yield from _options(code, arguments)
        elif code.startswith("`", place):
            place = code.find("`", place + 1) + 1 or len(code)
        else:
            return


def _switches(code: str) -> Iterator[tuple[int, str]]:
    for root in ROOT.finditer(code):
        yield from _chain(code, root.end())
    for match in ANYWHERE.finditer(code):
        yield match.start("name"), match["name"]
    for match in CONTEXT.finditer(code):
        group = "name" if match["name"] else "taken"
        yield match.start(group), match[group]


def check(context: Context) -> Iterator[Problem]:
    """Report each switch in the files of the tests."""
    for path, text in context.tree.ours(*SCRIPTS):
        if "/tests/" not in path:  # LAY-7 keeps every test there.
            continue
        code = SCRIPT_PIECE.sub(_blank, text)
        for line, name in sorted({(line_of(code, place), name) for place, name in _switches(code)}):
            yield Problem(path, line, RULE, f"`{name}` switches a test off, or every other one. Take it out.")
