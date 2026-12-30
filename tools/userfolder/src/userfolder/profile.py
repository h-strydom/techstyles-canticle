"""Finds the folder of the player, `Games/Age of Empires 2 DE/<a long number>` in the home folder of Windows."""

from pathlib import Path

GAME = "Age of Empires 2 DE"
NOBODY = "0"  # The game keeps a folder for nobody signed in. Mods there are of no use.
USED = ("profile/*", "savegame/*", "mods/mod-status.json")  # What the game writes while somebody plays.


class NoProfileError(Exception):
    """There is no folder of a player. The message says what to do."""


def games_folder() -> Path:
    """Return the folder that holds the folders of the players."""
    return Path.home() / "Games" / GAME


def _is_player(folder: Path) -> bool:
    whole = folder.absolute()
    of_the_game = whole.parent.name.casefold() == GAME.casefold()
    return whole.is_dir() and whole.name.isdigit() and whole.name != NOBODY and of_the_game


def _last_used(folder: Path) -> float:
    written = [path.stat().st_mtime for pattern in USED for path in folder.glob(pattern)]
    return max(written, default=folder.stat().st_mtime)


def find_profile(base: Path, named: str) -> tuple[Path, str]:
    """Return the folder of the player, and a line that says why it is this one when there was a choice.

    Raises:
        NoProfileError: there is none, or the named one is not there.
    """
    if named:
        folder = base / named if named.isdigit() else Path(named)
        if not _is_player(folder):
            raise NoProfileError(f"{folder} is not the folder of a player: a long number inside Games/{GAME}.")
        return folder, ""
    players = [folder for folder in base.glob("*") if _is_player(folder)]
    if not players:
        raise NoProfileError(
            f"There is no folder with a long number in {base}. Start the game once, close it, and try again."
        )
    chosen = max(players, key=_last_used)
    if len(players) == 1:
        return chosen, ""
    others = ", ".join(sorted(folder.name for folder in players if folder != chosen))
    return chosen, (
        f"There are folders of several players. Taken: {chosen.name}, which was used last. "
        f"For another one ({others}), add --profile NUMBER."
    )
