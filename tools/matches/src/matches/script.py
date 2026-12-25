"""Puts our map, our script and our own AI into the game."""

import re
from importlib.resources import files
from pathlib import PurePosixPath
from typing import cast

from matches.game import Game
from matches.lobby import MAP_NAME
from matches.plan import Batch, PlanError, git, last_commit
from matches.store import sha256

STATE_FILE = f"profile/{MAP_NAME}.xsdat"
_MAP_FILE = f"resources/_common/random-map-scripts/{MAP_NAME}.rms"
_SCRIPT_FILE = f"resources/_common/xs/{MAP_NAME}.xs"
_AI_FOLDER = "resources/_common/ai"
_OUR_FILES = f"{_AI_FOLDER}/canticle-files.txt"


def map_text(name: str, own: bytes | None = None) -> bytes:
    """Return the random map: one of the game, or the text of our own one. Our script goes in front."""
    return f"#includeXS {MAP_NAME}.xs\n".encode() + (own if own is not None else f"#include_drs {name}.rms\n".encode())


def _set(text: str, name: str, value: int) -> str:
    text, count = re.subn(rf"(?m)^const int {name} = \d+;", f"const int {name} = {value};", text)
    if count != 1:
        raise PlanError(f"The script has no place for {name}.")
    return text


def mark_of(script: bytes) -> int:
    """Return the mark that the script writes when the match begins."""
    return int(cast("list[bytes]", re.findall(rb"(?m)^const int cMark = (\d+);", script))[0])


def script_text(time_limit: int, map_content: bytes, *own: bytes) -> bytes:
    """Return our script with the time limit of the plan, and then the scripts of a test. The game reads one file.

    A short hash of the map and all scripts stands in it as a number. The script writes it, so that we see what plays.
    """
    text = (files("matches") / "installed" / f"{MAP_NAME}.xs").read_text(encoding="utf-8")
    text = _set(text, "cLimit", time_limit)
    # A number in a script has at most 9 digits.
    mark = int(sha256(b"\n".join([map_content, text.encode(), *own])), 16) % (10**9 - 1) + 1
    return b"\n".join([_set(text, "cMark", mark).encode(), *own])


def _files_of(batch: Batch, name: str, folder: str) -> tuple[str, dict[str, bytes]]:
    """Return the commit of one of our own AIs, and its files as they are committed."""
    commit = last_commit(batch.repository, folder)
    paths = git(batch.repository, "ls-tree", "-r", "--name-only", commit, "--", folder).decode().splitlines()
    if f"{folder}/{name}.ai" not in paths:
        raise PlanError(f'"{folder}" holds no file {name}.ai, so the game would not list the AI.')
    return commit, {
        PurePosixPath(path).relative_to(folder).as_posix(): git(batch.repository, "show", f"{commit}:{path}")
        for path in paths
    }


def _copy(game: Game, ours: dict[str, bytes]) -> None:
    """Copy our AIs, and remove what an earlier version of them left.

    A list in the game's folder says which files are ours. The names of all others are read, and never their text.
    """
    before = set((game.get(_OUR_FILES) or b"").decode().splitlines())
    if not before and not ours:
        return
    folders = {PurePosixPath(path).parent.as_posix() for path in ours}
    there = {
        name if folder == "." else f"{folder}/{name}"
        for folder in folders
        for name in game.names(_AI_FOLDER if folder == "." else f"{_AI_FOLDER}/{folder}")
    }
    others = {path.lower() for path in there - before}  # Windows does not tell large letters from small ones.
    clash = sorted(path for path in ours if path.lower() in others)
    if clash:
        raise PlanError(f"The game has an AI of somebody else with these files: {', '.join(clash)}. Rename ours.")
    game.put(_OUR_FILES, "\n".join(sorted(before | set(ours))).encode())
    for path, content in ours.items():
        game.put(f"{_AI_FOLDER}/{path}", content)
    for path in sorted(before - set(ours)):
        game.remove(f"{_AI_FOLDER}/{path}")
    game.put(_OUR_FILES, "\n".join(sorted(ours)).encode())


def install(game: Game, map_content: bytes, script: bytes) -> tuple[str, str]:
    """Write the map and the script, and return their hashes."""
    game.put(_MAP_FILE, map_content)
    game.put(_SCRIPT_FILE, script)
    return sha256(map_content), sha256(script)


def install_players(game: Game, batch: Batch, build: str) -> list[str]:
    """Copy our own AIs, and return the version of each player."""
    versions: list[str] = []
    ours: dict[str, bytes] = {}
    for player in batch.players:
        if player.folder:
            commit, content = _files_of(batch, player.ai, player.folder)
            if any(ours.get(path, new) != new for path, new in content.items()):
                raise PlanError("Our two AIs have files with the same name and other content.")
            ours |= content
            versions.append(commit)
        else:
            versions.append(player.version or build)
    _copy(game, ours)
    return versions
