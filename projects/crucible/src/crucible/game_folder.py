"""Finds the folder of the player, `Games/Age of Empires 2 DE/<a long number>` in the home folder of Windows."""

from dataclasses import dataclass
from pathlib import Path

GAME = "Age of Empires 2 DE"
NOBODY = "0"  # The game keeps a folder for nobody who is signed in.


class NoGameError(Exception):
    """There is no folder of a player. The message says what to do."""


@dataclass(frozen=True)
class Profile:
    """The folder of one player, and where the files of a battle stand in it."""

    folder: Path
    taken: str = ""  # a line that says which folder it is, and why this one

    def scenario(self, name: str) -> Path:
        """Return the file of a scenario, which the game lists under this name."""
        return self.folder / "resources" / "_common" / "scenario" / f"{name}.aoe2scenario"

    def report(self, name: str) -> Path:
        """Return the file that the script of this scenario writes."""
        return self.folder / "profile" / f"{name}.xsdat"


def _last_used(folder: Path) -> float:
    written = [path.stat().st_mtime for path in folder.glob("profile/*")]
    return max(written, default=folder.stat().st_mtime)


def find(named: Path | None = None, home: Path | None = None) -> Profile:
    """Return the named folder, or the one of the player who played last.

    Raises:
        NoGameError: there is none, or the named one has no folder for scenarios.
    """
    taken = ""
    if named is None:
        base = (home or Path.home()) / "Games" / GAME
        players = [p for p in base.glob("*") if p.is_dir() and p.name.isdigit() and p.name != NOBODY]
        if not players:
            raise NoGameError(f"There is no folder of a player in Games/{GAME}. Start the game once, and try again.")
        named = max(players, key=_last_used)
        if others := ", ".join(sorted(p.name for p in players if p != named)):
            taken = f" It was used last. Not taken: {others}. For another one, start with --profile FOLDER."
    profile = Profile(named, f"Player folder: {named.name}.{taken}")
    if not profile.scenario("x").parent.is_dir():
        raise NoGameError(f"{named} has no folder resources/_common/scenario. Is it the folder of a player?")
    return profile
