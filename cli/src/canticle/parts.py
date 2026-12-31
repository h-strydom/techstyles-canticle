"""What can be installed and removed. A new part of the project joins with one entry in `registry.py`."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from canticle.options import Options


@dataclass(frozen=True)
class Thing:
    title: str
    finished: bool = True
    published: bool = False  # On the mod site, where the player can subscribe to it.
    testing: bool = False  # Not finished, and there to be tried.

    @property
    def note(self) -> str:
        if self.finished:
            return ""
        return " (for testing)" if self.testing else " (unfinished)"

    @property
    def name(self) -> str:
        """The title up to the first comma, to be shown."""
        return self.title.partition(",")[0]


@dataclass(frozen=True)
class State:
    """How one thing stands in the player's folder."""

    thing: Thing
    here: bool = False  # A folder of this name is in the local mods.
    ours: bool = False  # And we installed it.
    version: str = ""
    subscribed: bool = False


@dataclass(frozen=True)
class Part:
    things: Callable[[], list[Thing]]
    states: Callable[[Path], list[State]]  # Of the player's `mods` folder.
    # The titles, and whether all finished ones are meant too. They return an exit code.
    install: Callable[[tuple[str, ...], bool, Options], int]
    remove: Callable[[tuple[str, ...], bool, Options], int]
