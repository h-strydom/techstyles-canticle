"""BOR-1, BOR-2 and BOR-3: files of other people have an origin and a licence, and stay as they came."""

import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.settings import BORROWED_FILE

LICENCE = re.compile(r"(licen[cs]e|copying)([.-].*)?", re.IGNORECASE)
NEEDED = ("Source", "Version", "Date")


def _check_origin(context: Context, folder: str) -> Iterator[Problem]:
    origin = f"{folder}ORIGIN.md"
    text = context.tree.text(origin) if context.tree.has(origin) else None
    missing = [word for word in NEEDED if not re.search(rf"^{word}: \S", text or "", re.MULTILINE)]
    if missing:
        lines = " and ".join(f"`{word}: ...`" for word in missing)
        yield Problem(origin, 1, "BOR-1", f"Say where these files come from. Missing here: {lines}.")
    names = (path.removeprefix(folder) for path in context.tree.files if path.startswith(folder))
    if not any(LICENCE.fullmatch(name) and (context.tree.text(folder + name) or "").strip() for name in names):
        text = "There is no licence file. Add the licence, or take the files out if there is none."
        yield Problem(folder, 0, "BOR-2", text)


def check(context: Context) -> Iterator[Problem]:
    """Check each origin folder, and that no commit edits a borrowed file."""
    for path in context.tree.files:
        if path.startswith("borrowed/") and not BORROWED_FILE.match(path) and path != "borrowed/README.md":
            yield Problem(path, 1, "BOR-1", "Put this file in a folder for its origin, such as borrowed/their-name/.")
    origins = {match.group(0) for match in map(BORROWED_FILE.match, context.tree.files) if match}
    for folder in sorted(origins):
        yield from _check_origin(context, folder)
    for work in context.change_sets():
        paths = {change.path for change in work.changes}
        for change in work.changes:
            match = BORROWED_FILE.match(change.path)
            if match and change.status in "MT" and f"{match.group(0)}ORIGIN.md" not in paths:
                text = "A borrowed file is never edited. A newer version of it also changes its ORIGIN.md."
                yield work.problem(change.path, "BOR-3", text)
