"""Puts our map, our script and our own AI into the game."""

import re
from importlib.resources import files
from pathlib import PurePosixPath

from matches.game import Game
from matches.lobby import MAP_NAME
from matches.plan import Batch, PlanError, git, last_commit
from matches.store import sha256

STATE_FILE = f"profile/{MAP_NAME}.xsdat"
_MAP_FILE = f"resources/_common/random-map-scripts/{MAP_NAME}.rms"
_SCRIPT_FILE = f"resources/_common/xs/{MAP_NAME}.xs"
_AI_FOLDER = "resources/_common/ai"


def map_text(name: str) -> bytes:
    """Return a random map that is the game's own one, with our script in front."""
    return f"#includeXS {MAP_NAME}.xs\n#include_drs {name}.rms\n".encode()


def script_text(time_limit: int) -> bytes:
    """Return our script with the time limit of the plan."""
    text = (files("matches") / "installed" / f"{MAP_NAME}.xs").read_text(encoding="utf-8")
    text, count = re.subn(r"(?m)^const int cLimit = \d+;", f"const int cLimit = {time_limit};", text)
    if count != 1:
        raise PlanError("The script has no place for the time limit.")
    return text.encode()


def _install_ai(game: Game, batch: Batch, name: str, folder: str) -> str:
    """Copy one of our own AIs as it is committed, and return the commit."""
    commit = last_commit(batch.repository, folder)
    paths = git(batch.repository, "ls-tree", "-r", "--name-only", commit, "--", folder).decode().splitlines()
    if f"{folder}/{name}.ai" not in paths:
        raise PlanError(f'"{folder}" holds no file {name}.ai, so the game would not list the AI.')
    for path in paths:
        content = git(batch.repository, "show", f"{commit}:{path}")
        game.put(f"{_AI_FOLDER}/{PurePosixPath(path).relative_to(folder)}", content)
    return commit


def install(game: Game, batch: Batch) -> tuple[str, str]:
    """Write the map and the script, and return their hashes."""
    own_map, script = map_text(batch.map), script_text(batch.time_limit)
    game.put(_MAP_FILE, own_map)
    game.put(_SCRIPT_FILE, script)
    return sha256(own_map), sha256(script)


def install_players(game: Game, batch: Batch, build: str) -> list[str]:
    """Copy our own AIs, and return the version of each player."""
    versions: list[str] = []
    for player in batch.players:
        if player.folder:
            versions.append(_install_ai(game, batch, player.ai, player.folder))
        else:
            versions.append(player.version or build)
    return versions
