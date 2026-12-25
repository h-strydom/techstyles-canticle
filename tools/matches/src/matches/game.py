"""What the runner needs from a game, wherever it runs. The rest of the package knows only this part.

`desktop.py` is the one that reaches a real game. A test uses an invented one.
"""

from enum import Enum
from typing import Protocol

from PIL import Image


class Status(Enum):
    """Whether the computer of the game answers."""

    RUNNING = "running"
    FROZEN = "frozen"
    OFF = "off"


class GameGoneError(Exception):
    """The game has no window, or its computer does not answer. A restart may help."""


class NoWindowError(GameGoneError):
    """The computer answers, and the game has no window. It may still be starting."""


class OtherWindowError(Exception):
    """Another window has the keyboard and the mouse, so nothing was sent. A person has to look."""


class UnreachableError(Exception):
    """The commands that reach the computer do not work. That says nothing about the game or its match."""


class Game(Protocol):
    """A computer with one game on it. Every call waits while that computer is frozen."""

    @property
    def frozen_seconds(self) -> float:
        """How long the computer stood still in total, seen from here."""
        ...

    def status(self) -> Status:
        """Look at the computer."""
        ...

    def seconds(self) -> float:
        """Read a clock that stands still while the computer is frozen."""
        ...

    def wait(self, seconds: float) -> None:
        """Let time pass, and then wait until the computer is not frozen."""
        ...

    def picture(self) -> Image.Image:
        """Take a picture of the game's window."""
        ...

    def click(self, x: int, y: int) -> None:
        """Click at a place in the window, and move the pointer out of the way. Only when the window is active."""
        ...

    def key(self, name: str) -> None:
        """Press one key, only when the window is active."""
        ...

    def write(self, text: str) -> None:
        """Type a text, only when the window is active."""
        ...

    def names(self, folder: str) -> list[str]:
        """List the files in a folder of the game's user folder. Nothing when there is no such folder."""
        ...

    def get(self, path: str) -> bytes | None:
        """Read a file in the game's user folder. None when it is not there."""
        ...

    def put(self, path: str, content: bytes) -> None:
        """Write a file in the game's user folder."""
        ...

    def remove(self, path: str) -> None:
        """Remove a file in the game's user folder, if it is there."""
        ...

    def build(self) -> str:
        """Read the version of the game program."""
        ...

    def start(self) -> None:
        """Start the computer and the game."""
        ...

    def stop(self) -> None:
        """Stop both."""
        ...
