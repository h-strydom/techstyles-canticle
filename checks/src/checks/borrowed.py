"""BOR-1, BOR-2, BOR-3, BOR-5 and BOR-7: files of other people have an origin and a licence, and stay as they came."""

import json
import re
from collections.abc import Iterator
from itertools import chain
from typing import cast

from checks.commands import git
from checks.context import ChangeSet, Context
from checks.history import Change
from checks.problem import Problem
from checks.settings import (
    BORROWED_FILE,
    GAME_ART,
    LONGEST_MISSION_WORD,
    MISSION_FILES,
    MISSION_FILES_ALLOWED,
    MISSION_TILES,
    MISSION_WORDS,
    PICTURES,
)

# How a file of the kind begins. A sound may have its title in front.
BEGINS = {".webp": re.compile(rb"RIFF....WEBP", re.DOTALL), ".mp3": re.compile(rb"ID3|\xff[\xe0-\xff]")}
SCRIPT = re.compile(rb"\(\s*(defrule|defconst)|#load-if", re.IGNORECASE)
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
    commits = [ChangeSet(commit.changes, commit) for commit in context.commits]
    for work in (*commits, ChangeSet(context.pending)):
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


def _tiles(found: dict[str, object]) -> Iterator[str]:
    """Give the tiles of a mission that are not as many as its map has. Two letters stand for each."""
    for name in MISSION_TILES & found.keys():
        rows = cast("list[object]", found[name]) if isinstance(found[name], list) else [found[name]]
        width, height = found.get("width"), found.get("height")
        if len(rows) != height or not all(
            isinstance(row, str) and len(row) == 2 * cast("int", width) and re.fullmatch("[0-9a-f]*", row)
            for row in rows
        ):
            yield f"{name} that do not fit the map"


def _foreign_words(found: object) -> Iterator[str]:
    """Give every key that a mission may not have, and every text in it that is too long to be a name."""
    if isinstance(found, dict):
        for key, value in cast("dict[str, object]", found).items():
            if key not in MISSION_WORDS:
                yield key
            if key not in MISSION_TILES:
                yield from _foreign_words(value)
    elif isinstance(found, list):
        for value in cast("list[object]", found):
            yield from _foreign_words(value)
    elif isinstance(found, str) and len(found) > LONGEST_MISSION_WORD:
        yield found[:20]


def _mission_problem(text: str) -> str:
    try:
        found = cast("object", json.loads(text))
    except json.JSONDecodeError:
        return "This is no mission in our form."
    if not isinstance(found, dict):
        return "This is no mission in our form."
    mission = cast("dict[str, object]", found)
    strange = next(chain(_foreign_words(mission), _tiles(mission)), "")
    return f"A mission holds only what its form names. Not allowed: {strange}" if strange else ""


def _inside(name: str, content: bytes) -> str:
    """Say what is wrong with what is in a file, whatever its name says."""
    for ending, begins in BEGINS.items():
        if name.endswith(ending) and not begins.match(content):
            return f"This is no {ending} file."
    if name.endswith((".json", ".md")) and SCRIPT.search(content):
        return "This is an AI script. None may enter."
    return _mission_problem(content.decode(errors="replace")) if name.startswith("missions/") else ""


def _check_missions(context: Context) -> Iterator[Problem]:
    """Look for an AI script that came in with the missions, as a file or inside of one."""
    for path in context.tree.files:
        name = path.removeprefix(MISSION_FILES)
        if name == path:
            continue
        if not MISSION_FILES_ALLOWED.fullmatch(name):
            yield Problem(path, 0, "BOR-7", "Only what `ror-missions keep` makes may be here. It leaves the AI out.")
        elif problem := _inside(name, (context.tree.root / path).read_bytes()):
            yield Problem(path, 0, "BOR-7", problem)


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
    yield from _check_missions(context)
    problems = _check_history(context)
    # The quick run reads the commits only to know the old versions. It reports what is staged.
    yield from (problem for problem in problems if not (context.staged and problem.path.startswith("commit ")))
