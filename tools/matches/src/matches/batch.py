"""Plays the matches of a batch one after the other, and goes on where it stopped."""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

from matches.game import GameGoneError, Status
from matches.match import COMPUTER_ORDERS, Match, MatchLeftError, WrongMatchError
from matches.recording import RecordingError
from matches.state import StateError
from matches.store import Running, add_line, experiment_lines, lines_of

RESTARTS = 2
MOST_VOID = 3


class BatchStoppedError(Exception):
    """Too much went wrong. A person has to look."""


@dataclass
class Runner:
    """Plays one batch."""

    match: Match
    say: Callable[[str], None]
    _lost_before_the_start: int = field(default=0, init=False)

    def run(self) -> bool:
        """Play until the plan is done, and return whether it is. It is not when the time was over between two matches.

        Raises:
            BatchStoppedError: The game hung too often, too many matches do not count, or the computer players gave
                more orders to units than the plan allows.
            WrongMatchError: The match that runs is not the one of the plan.
            StateError: The file of the script has a form that we do not know.
            RecordingError: The recording has one.
        """
        match = self.match
        self._start_the_game()
        while (left := self._left()) > 0:
            running = match.store.running(match.batch)
            try:
                running = self._go_on(running)
                if running is None:
                    if match.time_is_over():
                        return False
                    match.eyes.wait_for_game()
                    self.say(f"{left} to play")
                    running = match.begin()
                match.follow(running)
                self._store(match.finish(running))
            except MatchLeftError as reason:
                if running:
                    self._store(match.void(running, "left", str(reason)))
            except (WrongMatchError, StateError, RecordingError) as reason:
                # The next match would end like this too, such as after an update of the game. A person has to look.
                if running:
                    ended = "wrong settings" if isinstance(reason, WrongMatchError) else "unreadable"
                    self._store(match.void(running, ended, str(reason)))
                raise
            except GameGoneError as reason:
                self._after_hang(match.store.running(match.batch), str(reason))
        return True

    def _start_the_game(self) -> None:
        if self.match.game.status() is Status.OFF:
            self.say("The game is off, starting it.")
            self.match.game.start()

    def _left(self) -> int:
        # Playing on until a match is quiet would choose the matches by what happened in them.
        if any(line.get("ended") == COMPUTER_ORDERS for line in experiment_lines(self.match.batch.path.parent)):
            raise BatchStoppedError("The computer players gave orders to units (F-0041). That ends the experiment.")
        lines = lines_of(self.match.batch)
        void = sum(line["result"] == "void" for line in lines)
        if void >= MOST_VOID:
            raise BatchStoppedError(f"{void} matches of this batch do not count. Look at their notes.")
        return self.match.batch.matches - (len(lines) - void)

    def _go_on(self, running: Running | None) -> Running | None:
        """Return the match that still runs. Forget a note about one that is stored, or that never began."""
        if running is None:
            return None
        name = running.folder.rpartition("/")[2]
        stored = any(line["started"] == running.started for line in lines_of(self.match.batch))
        if stored or not self.match.is_under_way():
            self.match.store.forget()
            return None
        self.say(f"Going on with {name}")
        return running

    def _store(self, line: dict[str, object]) -> None:
        path = add_line(self.match.batch, line)
        self.match.store.forget()
        self.say(f"{line['ended']}: result {line['result']} after {line['seconds']} s, in {path.name}")

    def _after_hang(self, running: Running | None, reason: str) -> None:
        self.say(f"The game hangs or is gone. {reason}")
        if running:
            self._store(self.match.void(running, "hang", reason))
        else:
            self._lost_before_the_start += 1
        hangs = Counter(line["ended"] for line in lines_of(self.match.batch))["hang"] + self._lost_before_the_start
        if hangs > RESTARTS:
            raise BatchStoppedError(f"The game was restarted {RESTARTS} times and hangs again. {reason}")
        self.say("Restarting it.")
        self.match.game.stop()
        self.match.game.start()
