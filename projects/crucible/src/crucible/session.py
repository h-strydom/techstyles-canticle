"""What the screen can ask for. It only shows what comes from here."""

import contextlib
import hashlib
import threading
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import final

import logbook
from crucible import game_folder, melee_log, report, scenario_file
from crucible.battle import Battle, new_mark
from crucible.give.commands import UndeliverableError
from crucible.maps.make import NoMapError
from crucible.places import NoRoomError
from crucible.report import Outcome, Report, Tally

SCENARIO = "canticle-crucible"  # The old Crucible writes "Crucible", and that file stays as it is.
FINAL = (Outcome.WON, Outcome.LOST)  # what a later report does not change


@dataclass(frozen=True)
class View:
    """What the screen shows."""

    outcome: str  # an Outcome, or "ready" before the first battle
    scenario: str = SCENARIO
    second: int = 0
    error: str = ""
    said: str = ""  # at an end: what the game said, to find out which part of it can be trusted
    folder: str = ""
    difficulty: str = ""  # as the game played it
    defeated: tuple[bool, ...] = ()  # for each enemy, whether he fell while you stood
    version: int = 0  # of the report
    players: tuple[Tally, ...] = ()  # what the report holds of each


def _keep_scenario(written: Path, mark: int) -> None:
    with contextlib.suppress(OSError):
        digest = hashlib.sha256(written.read_bytes()).hexdigest()
        logbook.event("scenario written", mark=mark, path=written, sha256=digest)
    logbook.copy(written, f"battle-{mark}", written.name)


@final
class Session:
    """The battle that is out. Closing the app forgets it here; whoever kept its mark can watch it again."""

    def __init__(self, profile: Path | None = None, settled: float = 0.0) -> None:
        """Take the folder of the player, or leave it empty to find it at the first battle.

        A report is opened only `settled` seconds after the game wrote it, so that the two never hold it at once.
        """
        self._settled = settled
        self._named = profile
        self._battle: Battle | None = None
        self._file: Path | None = None
        self._report = Report(Outcome.NOT_SEEN)
        self._folder = ""
        self._unread: bytes = b""  # a file that could not be read, to see whether it stays so
        self._lock = threading.Lock()  # the window calls from a thread of its own for each call

    def play(self, *, short: bool = False, battle: Battle | None = None) -> View:
        """Put a battle into the game, a new one unless given. A battle that had no result yet counts as nothing."""
        with self._lock:
            before = self._view(wait=False)  # reads the report of the old battle a last time
            battle = battle or Battle(seed=new_mark(), mark=new_mark(), short=short)
            try:
                profile = game_folder.find(self._named)
                scenario_file.write(battle, profile.scenario(SCENARIO))
            except (game_folder.NoGameError, NoMapError, NoRoomError, UndeliverableError, OSError) as error:
                logbook.failure("scenario not written", error, mark=battle.mark)
                return replace(before, error=str(error))
            _keep_scenario(profile.scenario(SCENARIO), battle.mark)
            file = profile.report(SCENARIO)
            with contextlib.suppress(OSError):  # the number of the battle keeps an old report from counting
                file.unlink(missing_ok=True)
            self._battle, self._file, self._report = battle, file, Report(Outcome.NOT_SEEN)
            self._folder = profile.taken
            return self._view()

    def watch(self, mark: int) -> None:
        """Wait again for the battle with this mark, which an earlier run of the app put into the game."""
        with self._lock:
            if self._battle is not None:
                return
            try:
                profile = game_folder.find(self._named)
            except game_folder.NoGameError:
                return  # asked again, it looks again
            self._battle, self._file = Battle(seed=0, mark=mark), profile.report(SCENARIO)
            self._folder = profile.taken

    def forget(self) -> None:
        """Stop waiting for the battle."""
        with self._lock:
            self._battle, self._file, self._report = None, None, Report(Outcome.NOT_SEEN)

    def view(self) -> View:
        """Read the report of the game again, unless the battle has its result."""
        with self._lock:
            return self._view()

    def _view(self, *, wait: bool = True) -> View:
        if self._battle is None or self._file is None:
            return View("ready")
        if self._report.outcome not in FINAL and not (wait and self._just_written(self._file)):
            self._read(self._file, self._battle)
        found = self._report
        return View(
            found.outcome.value,
            second=found.second,
            said=found.said,
            folder=self._folder,
            difficulty=found.difficulty,
            defeated=found.defeated,
            version=found.version,
            players=found.players,
        )

    def _just_written(self, file: Path) -> bool:
        with contextlib.suppress(OSError):
            return 0 <= time.time() - file.stat().st_mtime < self._settled
        return False

    def _read(self, file: Path, battle: Battle) -> None:
        try:
            content = file.read_bytes()
        except OSError:  # not there yet, or the game holds it just now
            return
        found = report.read(content, battle.mark)
        if found.outcome is Outcome.NOT_SEEN:
            if content == self._unread:  # the game is not in the middle of writing it
                found = report.read(content, battle.mark, cut=True)
            self._unread = content
        if found.outcome is not Outcome.NOT_SEEN:  # the game may be in the middle of writing it
            self._write_down(found, battle.mark, content)
            self._report = found

    def _write_down(self, found: Report, mark: int, content: bytes) -> None:
        """Log a report once for each change of what was made of it, and keep its bytes beside the log."""
        judged = (found.outcome, found.defeated, found.said)
        changed = judged != (self._report.outcome, self._report.defeated, self._report.said)
        melee_log.report(mark, content, changed)
        if not changed:
            return
        logbook.event(
            "report",
            mark=mark,
            judged=found.outcome.value,
            second=found.second,
            defeated=found.defeated,
            said=found.said,
            difficulty=found.difficulty,
            players=found.players,
            sha256=hashlib.sha256(content).hexdigest(),
        )
