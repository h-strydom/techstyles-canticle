"""What the screen can ask for. It only shows what comes from here."""

import contextlib
import secrets
import threading
from dataclasses import dataclass, replace
from pathlib import Path
from typing import final

from crucible import game_folder, report, scenario_file
from crucible.battle import Battle
from crucible.field_maker import NoMapError
from crucible.report import Outcome, Report

SCENARIO = "canticle-crucible"  # The old Crucible writes "Crucible", and that file stays as it is.
FINAL = (Outcome.WON, Outcome.LOST)  # what a later report does not change


def _number() -> int:
    return secrets.randbelow(10**9 - 1) + 1


@dataclass(frozen=True)
class View:
    """What the screen shows."""

    outcome: str  # an Outcome, or "ready" before the first battle
    scenario: str = SCENARIO
    second: int = 0
    error: str = ""
    said: str = ""  # at an end: what the game said, to find out which part of it can be trusted
    folder: str = ""


@final
class Session:
    """The battle of this run of the app. Closing the app forgets it, and nothing is lost by that."""

    def __init__(self, profile: Path | None = None) -> None:
        """Take the folder of the player, or leave it empty to find it at the first battle."""
        self._named = profile
        self._battle: Battle | None = None
        self._file: Path | None = None
        self._report = Report(Outcome.NOT_SEEN)
        self._folder = ""
        self._lock = threading.Lock()  # the window calls from a thread of its own for each call

    def play(self, *, short: bool = False) -> View:
        """Make a new battle and put it into the game. A battle that had no result yet counts as nothing."""
        with self._lock:
            before = self._view()  # reads the report of the old battle a last time
            battle = Battle(seed=_number(), mark=_number(), short=short)
            try:
                profile = game_folder.find(self._named)
                scenario_file.write(battle, profile.scenario(SCENARIO))
            except (game_folder.NoGameError, NoMapError, OSError) as error:
                return replace(before, error=str(error))
            file = profile.report(SCENARIO)
            with contextlib.suppress(OSError):  # the number of the battle keeps an old report from counting
                file.unlink(missing_ok=True)
            self._battle, self._file, self._report = battle, file, Report(Outcome.NOT_SEEN)
            self._folder = profile.taken
            return self._view()

    def view(self) -> View:
        """Read the report of the game again, unless the battle has its result."""
        with self._lock:
            return self._view()

    def _view(self) -> View:
        if self._battle is None or self._file is None:
            return View("ready")
        if self._report.outcome not in FINAL:
            self._read(self._file, self._battle)
        found = self._report
        return View(found.outcome.value, second=found.second, said=found.said, folder=self._folder)

    def _read(self, file: Path, battle: Battle) -> None:
        try:
            found = report.read(file.read_bytes(), battle.mark)
        except OSError:  # not there yet, or the game holds it just now
            return
        if found.outcome is not Outcome.NOT_SEEN:  # the game may be in the middle of writing it
            self._report = found
