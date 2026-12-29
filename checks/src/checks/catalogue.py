"""UI-2: every shared part is shown in a catalogue.

The parts are what an `index.ts` of parts exports. A test of its package compares these values with the parts that
the catalogue shows, so that no way of writing an export gets past. What is left here is that nothing stands beside
that list, and that the test is there.
"""

import posixpath
import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import CATALOGUE_TEST, PARTS_FILE, PARTS_INDEX
from checks.source import without_comments

RULE = "UI-2"
# An export of values from a file beside the list. `export type {` gives no part.
EXPORTED = re.compile(r"""\bexport\s*(?:\*|\{[^}]*\})\s*from\s*["']\./(?P<file>[\w-]+\.tsx)["']""")
WHOLE = re.compile(r"""\bimport\s*\*\s*as\s+\w+\s+from\s*["']\.\./src/(?:parts/)?index\.ts["']""")


def _code(context: Context, path: str) -> str:
    return without_comments(path, context.tree.text(path) or "") if context.tree.has(path) else ""


def check(context: Context) -> Iterator[Problem]:
    """Report a file of parts that its list does not name, and a list without its test."""
    for path in context.tree.files:
        if PARTS_FILE.fullmatch(path):
            index = f"{posixpath.dirname(path)}/index.ts"
            if posixpath.basename(path) not in EXPORTED.findall(_code(context, index)):
                yield Problem(path, 1, RULE, f"Export the parts of this file in {index}, or move it out of the parts.")
        elif PARTS_INDEX.fullmatch(path):
            test = f"{path.partition('/src/')[0]}/{CATALOGUE_TEST}"
            if not WHOLE.search(_code(context, test)):
                text = f"{test} compares all of this list with the catalogue. Import it there with `import * as`."
                yield Problem(path, 1, RULE, text)
