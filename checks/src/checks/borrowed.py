"""BOR-1, BOR-2, BOR-3 and BOR-5: files of other people have an origin and a licence, and stay as they came."""

import re
from collections.abc import Iterator

from checks.commands import git
from checks.context import ChangeSet, Context
from checks.history import Change
from checks.problem import Problem
from checks.settings import BORROWED_FILE, GAME_ART, PICTURES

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


def _version(origin: str) -> str:
    """Return the lines that say which version this is."""
    return "\n".join(re.findall(r"^(?:Source|Version): .*", origin, re.MULTILINE))


def _new_files(changes: tuple[Change, ...]) -> Iterator[tuple[Change, str]]:
    """Give each added or changed file with the folder of its origin."""
    for change in changes:
        match = BORROWED_FILE.match(change.path)
        if match and change.status != "D" and not change.path.endswith("/ORIGIN.md"):
            yield change, match.group(0)


def _check_history(context: Context) -> Iterator[Problem]:
    """Within one version, a file never gets other content, not even under a new name or after it was removed."""
    seen: dict[tuple[str, str], str] = {}
    known: set[tuple[str, str]] = set()
    commits = [ChangeSet(commit.changes, "", commit) for commit in context.commits]
    for work in (*commits, ChangeSet(context.pending, "HEAD")):
        paths = {change.path for change in work.changes}
        versions: set[tuple[str, str]] = set()
        for change, folder in _new_files(work.changes):
            origin = f"{folder}ORIGIN.md"
            version = _version(context.after(work, origin))
            versions.add((folder, version))
            blob = change.blob or git(context.repository, "hash-object", "--", change.path).strip()
            unannounced = (change.path, version) not in seen and (folder, version) in known and origin not in paths
            if seen.setdefault((change.path, version), blob) != blob or unannounced:
                text = (
                    "A borrowed file is never edited, also not by way of a new name. A newer version changes Version in"
                    + " ORIGIN.md. One more file from the same version gets a word in ORIGIN.md, in the same commit."
                )
                yield work.problem(change.path, "BOR-3", text)
        known |= versions


def check(context: Context) -> Iterator[Problem]:
    """Check each origin folder, and that nothing edits a borrowed file."""
    for path in context.tree.files:
        if path.startswith("borrowed/") and not BORROWED_FILE.match(path) and path != "borrowed/README.md":
            yield Problem(path, 1, "BOR-1", "Put this file in a folder for its origin, such as borrowed/their-name/.")
    origins = {match.group(0) for match in map(BORROWED_FILE.match, context.tree.files) if match}
    for folder in sorted(origins):
        yield from _check_origin(context, folder)
    for path in context.tree.files:
        name = path.removeprefix(GAME_ART)
        if path != name and not (name == "ORIGIN.md" or LICENCE.fullmatch(name) or name.lower().endswith(PICTURES)):
            yield Problem(path, 0, "BOR-5", "Only pictures that a project shows may be here, no other files of a game.")
    problems = _check_history(context)
    # The quick run reads the commits only to know the old versions. It reports what is staged.
    yield from (problem for problem in problems if not (context.staged and problem.path.startswith("commit ")))
