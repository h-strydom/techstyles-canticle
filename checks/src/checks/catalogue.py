"""UI-2: every shared part has its entry in the catalogue, where all of them can be seen.

That the catalogue renders is what its own test says, and the check `pages` builds it.
"""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import CATALOGUE, SHARED_PARTS
from checks.source import line_of, without_comments

RULE = "UI-2"
# A part is a function with a capital and a small letter: a list of names in capitals is not one.
PART = re.compile(r"^export (?:default )?(?:async )?(?:function|const|class) (?P<name>[A-Z][a-z]\w*)", re.MULTILINE)
ENTRY = re.compile(r"\bpart:\s*(?P<name>\w+)")


def check(context: Context) -> Iterator[Problem]:
    """Report each shared part that no entry of the catalogue shows."""
    parts: list[tuple[str, int, str]] = []
    shown: set[str] = set()
    for path, text in context.tree.ours(".ts", ".tsx"):
        if not path.startswith(SHARED_PARTS):
            continue
        code = without_comments(path, text)
        if path.startswith(CATALOGUE):
            shown.update(found["name"] for found in ENTRY.finditer(code))
        elif path.endswith(".tsx"):
            parts += [(path, line_of(code, found.start()), found["name"]) for found in PART.finditer(code)]
    for path, line, name in parts:
        if name not in shown:
            text = f"{name} is not in the catalogue. Add an entry with `part: {name}` and its states in {CATALOGUE}."
            yield Problem(path, line, RULE, text)
