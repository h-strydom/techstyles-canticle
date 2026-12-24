"""WRI-2: every link inside the repository works."""

import posixpath
import re
from collections.abc import Iterator
from urllib.parse import unquote

from checks.context import Context
from checks.markdown import anchors, links
from checks.problem import Problem

OUTSIDE = re.compile(r"[a-z][a-z+.-]*:", re.IGNORECASE)


def _wrong(context: Context, path: str, target: str) -> str | None:
    file, _, anchor = unquote(target).partition("#")
    if file.startswith("/"):
        return f"Start the link {target} at this file, not with a slash."
    to = posixpath.normpath(posixpath.join(posixpath.dirname(path), file)) if file else path
    if not context.tree.has(to):
        return f"The link {target} leads to nothing. The names must match, also in capitals."
    if anchor and to.endswith(".md") and anchor not in anchors(context.tree.text(to) or ""):
        return f"There is no heading for #{anchor} in {to}."
    return None


def check(context: Context) -> Iterator[Problem]:
    """Report each link that leads nowhere. Links to websites are not opened."""
    for path, text in context.tree.ours(".md"):
        for link in links(text):
            if OUTSIDE.match(link.target):
                continue
            wrong = _wrong(context, path, link.target)
            if wrong:
                yield Problem(path, link.line, "WRI-2", wrong)
