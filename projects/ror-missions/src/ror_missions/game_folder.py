"""Finds the installed AoE2 DE: in every Steam library, or in the folder of the Xbox app."""

import os
import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from string import ascii_uppercase
from typing import cast

from ror_missions.book import BOOK, FONT
from ror_missions.cursor import UnreadableError

APP = "813780"
NOT_FOUND = """Age of Empires II: Definitive Edition was not found on this PC. Name its folder: --game FOLDER.
In Steam: right-click the game, Manage, Browse local files."""
NEEDED = (BOOK, FONT)
QUOTED = r'"{}"\s+"((?:[^"\\]|\\.)*)"'  # A value in a file of Steam, where a backslash is written twice.


def _values(path: Path, key: str) -> list[str]:
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    found = cast("list[str]", re.findall(QUOTED.format(key), text))
    return [value.replace("\\\\", "\\") for value in found]


def steam_games(steams: Iterable[Path]) -> list[Path]:
    """Return the folders of the game in all libraries of these Steam folders."""
    games: list[Path] = []
    for steam in steams:
        libraries = [steam, *map(Path, _values(steam / "steamapps" / "libraryfolders.vdf", "path"))]
        for library in libraries:
            apps = library / "steamapps"
            names = _values(apps / f"appmanifest_{APP}.acf", "installdir")
            games += [apps / "common" / name for name in names]
    return list(dict.fromkeys(games))


def _registry() -> list[Path]:
    """Ask Windows where Steam is. Elsewhere there is nothing to ask."""
    if sys.platform != "win32":
        return []
    import winreg  # noqa: PLC0415 it exists only on Windows

    found: list[Path] = []
    for root, key, name in (
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
    ):
        try:
            with winreg.OpenKey(root, key) as opened:
                value = cast("object", winreg.QueryValueEx(opened, name)[0])
        except OSError:
            continue
        found.append(Path(str(value)))
    return found


def _xbox_app() -> list[Path]:
    """The Xbox app puts a game into XboxGames on the drive that the player chose. Older places cannot be read."""
    if sys.platform != "win32":
        return []
    folders = (Path(f"{letter}:/XboxGames") for letter in ascii_uppercase)
    return [game / "Content" for folder in folders if folder.is_dir() for game in folder.glob("Age of Empires II*")]


def candidates() -> list[Path]:
    """Return every folder of this PC that may hold the game."""
    usual = [Path(base) / "Steam" for name in ("ProgramFiles(x86)", "ProgramFiles") if (base := os.environ.get(name))]
    return [*steam_games([*_registry(), *usual]), *_xbox_app()]


def _has_game(folder: Path) -> bool:
    return all((folder / needed).is_file() for needed in NEEDED)


def find_game(named: Path | None, search: Callable[[], list[Path]] = candidates) -> Path:
    """Return the folder of the game: the named one, or the first that is found.

    Raises:
        UnreadableError: there is no game there.
    """
    if named is not None:
        if _has_game(named):
            return named
        raise UnreadableError(f"Age of Empires II DE is not in {named}. Name the folder that holds widgetui.")
    for folder in search():
        if _has_game(folder):
            return folder
    raise UnreadableError(NOT_FOUND)
