"""UI-1: a raw control does not come in through a constant, such as `const Tag = "button"`.

A name with a capital can stand as a tag. The linter sees the tags that are written out, and not these.
"""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import RAW_CONTROLS, SHARED_PARTS
from checks.source import SCRIPTS, line_of, without_comments

KEPT = re.compile(rf"""\b[A-Z]\w*\s*[:=]\s*(?P<quote>["'`])(?P<tag>{"|".join(RAW_CONTROLS)})(?P=quote)""")


def check(context: Context) -> Iterator[Problem]:
    """Refuse the name of a raw control kept under a name that can be a tag."""
    for path, text in context.tree.ours(*SCRIPTS):
        if path.startswith(SHARED_PARTS):
            continue
        code = without_comments(path, text)
        for found in KEPT.finditer(code):
            message = f'"{found["tag"]}" is kept here as a tag. Use a part from tools/interface.'
            yield Problem(path, line_of(code, found.start()), "UI-1", message)
