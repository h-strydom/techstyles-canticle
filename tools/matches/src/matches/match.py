"""Plays one match: starts it, follows the file of our script, and compares who won."""

import contextlib
import io
import math
from collections.abc import Callable
from dataclasses import dataclass

from PIL import Image

from matches import recording, state
from matches.game import Game, GameGoneError
from matches.lobby import MAP_NAME, Eyes, Lobby, UnknownScreenError
from matches.pictures import SCREENS, is_black, winner_on_page
from matches.plan import CIVILIZATIONS, DIFFICULTIES, SPEEDS, Batch
from matches.script import STATE_FILE, install, install_players, map_text, mark_of, script_text
from matches.store import Running, Store, now, sha256

_LOOK_SECONDS = 3
_LOOKS = 10  # for one whole file
_LOAD_SECONDS = 150
_STILL_SECONDS = 90  # without one more game second
_WINDOW_SECONDS = 15
_MEASURE_SECONDS = 10
_SLOW = 0.75  # below this part of the wanted speed, a press of the key was lost
_FILE_SECONDS = 30
_LATE_SECONDS = 5  # that the end in the file may differ from the end in the recording
COMPUTER_ORDERS = "computer orders"  # how a match ended in which the computer players gave too many of them
_RECORDINGS = "savegame"
_LAST_PAGE = "statistics.png"


class MatchLeftError(Exception):
    """The game is on another screen, although the match did not end."""


class WrongMatchError(Exception):
    """The match that runs is not the one of the plan."""


class PauseError(Exception):
    """The time that the runner got is over. The match goes on without it."""


@dataclass
class Match:
    """What is needed to play the matches of one batch."""

    game: Game
    eyes: Eyes
    store: Store
    batch: Batch
    runner: str
    say: Callable[[str], None]
    time_is_over: Callable[[], bool]

    def begin(self) -> Running:
        """Install our files, set everything and start the match."""
        build = self.game.build()
        versions = install_players(self.game, self.batch, build)
        batch, own = self.batch, self.batch.own_files
        map_content = map_text(batch.map, own.get(batch.map))
        script = script_text(batch.time_limit, map_content, *(own[path] for path in batch.scripts))
        map_sha256, script_sha256 = install(self.game, map_content, script)
        lobby = Lobby(self.eyes)
        lobby.open()
        lobby.set(self.batch)
        self.game.remove(STATE_FILE)
        running = Running(
            batch=self.batch.name,
            commit=self.batch.commit,
            folder=self.store.new_folder(self.batch),
            started=now().isoformat(),
            build=build,
            versions=versions,
            map_sha256=map_sha256,
            script_sha256=script_sha256,
            mark=mark_of(script),
            runner=self.runner,
            recordings_before=self.game.names(_RECORDINGS),
        )
        self.store.remember(running)
        lobby.start()
        return running

    def _state_file(self) -> bytes:
        """Fetch the file of the script.

        When the script of a test begins it again and again, a look can find it empty or half written.
        """
        looks = 1 if self.batch.state_each_second else _LOOKS
        while True:
            content = self.game.get(STATE_FILE) or b""
            looks -= 1
            if looks == 0:
                return content
            try:
                found = state.read(content)
            except state.StateError:
                return content  # Another look would not help. Whoever reads it says what is wrong.
            if found.start and found.seconds and not found.cut:
                return content
            self.game.wait(0.1)

    def read_state(self) -> state.State:
        """Read what the script wrote so far."""
        return state.read(self._state_file())

    def is_under_way(self) -> bool:
        """Say whether the match that the note names really began. If not, the game still shows its menus."""
        return self.read_state().start is not None or self.eyes.references.screen(self.game.picture()) is None

    def follow(self, running: Running) -> None:
        """Wait until the match is over.

        Raises:
            GameGoneError: Nothing moves any more.
            MatchLeftError: The match is gone without an end.
            WrongMatchError: Other civilisations, another difficulty or another limit play.
            PauseError: The runner has to stop now.
            StateError: No script runs, so one of the test may have a mistake.
        """
        start = self._wait_for_start(running)
        self._check(start, running)
        frozen = self.game.frozen_seconds
        try:
            self._set_speed(running)
            self._wait_for_end(running)
        finally:
            stood_still = round(self.game.frozen_seconds - frozen)
            if stood_still:
                running.notes.append(f"The computer of the game stood still for about {stood_still} s.")
                self.store.remember(running)

    def _wait_for_start(self, running: Running) -> state.Start:
        until = self.game.seconds() + _LOAD_SECONDS
        while True:
            start = self.read_state().start
            if start:
                return start
            if self.game.seconds() > until:
                picture = self.game.picture()
                if not self.batch.scripts or is_black(picture) or self.eyes.references.screen(picture):
                    raise self._why_still()
                self._keep_picture(running, "message.png")
                text = "No script ran. One of the test may have a mistake, and the game shows which in message.png."
                raise state.StateError(text)
            self.game.wait(1)

    def _check(self, start: state.Start, running: Running) -> None:
        wanted = tuple(CIVILIZATIONS[player.civilization] for player in self.batch.players)
        found = (start.civilizations, start.difficulty, start.limit)
        planned = (wanted, DIFFICULTIES[self.batch.difficulty], self.batch.time_limit)
        if found != planned:
            text = "Civilisations, difficulty and time limit in the match are not those of the plan"
            raise WrongMatchError(f"{text}: {found} and not {planned}.")
        if start.mark != running.mark:
            raise WrongMatchError(
                f"Another map or script plays than the installed one: {start.mark}, not {running.mark}."
            )

    def _last_second(self) -> int:
        return max(self.read_state().seconds, default=0)

    def _set_speed(self, running: Running) -> None:
        """Press the keys once, read the speed back, and correct it once. The line says so when it is still another."""
        if running.speed_checked:
            return
        if not running.keys_sent:
            if self.eyes.wait_for(*SCREENS, seconds=60) != "match":
                return  # The match ended or was left while no runner looked. What waits for the end finds out.
            running.keys_sent = True
            self.store.remember(running)
            self._press("j", SPEEDS[self.batch.speed])
        for again in (True, False):
            speed = self._measure()
            self.say(f"  speed {speed:.1f}")
            if self.eyes.references.screen(self.game.picture()) != "match":
                return  # Something else happened. What waits for the end finds out what.
            if speed > 0 and _SLOW < speed / self.batch.speed < 1 / _SLOW:
                break
            if again:
                steps = round(math.log2(self.batch.speed / speed)) if speed > 0 else 0
                self._press("j" if steps > 0 else "k", abs(steps))
        else:
            self._note(running, f"The match ran at speed {speed:.1f} after the start.")
        running.speed_checked = True
        self.store.remember(running)

    def _press(self, key: str, times: int) -> None:
        for _ in range(times):
            _ = self.eyes.look("match")
            self.game.key(key)
            self.game.wait(0.5)

    def _measure(self) -> float:
        since, at = self.game.seconds(), self._last_second()
        self.game.wait(_MEASURE_SECONDS)
        return (self._last_second() - at) / (self.game.seconds() - since)

    def _wait_for_end(self, running: Running) -> None:
        since, told = self.game.seconds() - running.still, 0
        while True:
            found = self.read_state()
            if found.ended:
                return
            second = max(found.seconds, default=0)
            if second > running.second:
                running.second, since = second, self.game.seconds()
            running.still = self.game.seconds() - since
            if running.still > _WINDOW_SECONDS:
                # After a crash there is no window, and the picture says so.
                if self.eyes.references.screen(self.game.picture()) == "ended":
                    return  # The file of the script has no end, but the match has.
                if running.still > _STILL_SECONDS:
                    raise self._why_still()
            if second // 600 > told:
                told = second // 600
                self.say(f"  {second // 60} minutes of the game")
            if self.time_is_over():
                self.store.remember(running)
                raise PauseError
            self.game.wait(_LOOK_SECONDS)

    def _why_still(self) -> Exception:
        """Look at the screen when no game second passes. Asking for the picture can fail too, and says the same."""
        picture = self.game.picture()
        screen = self.eyes.references.screen(picture)
        if is_black(picture):
            return GameGoneError("The window is black, and the time of the game stands still.")
        if screen == "match":
            _ = self.eyes.keep(f"still-{now():%Y%m%d-%H%M%S}", picture)
            return GameGoneError("The time of the game stands still.")
        if screen:
            return MatchLeftError(f"The game shows the screen {screen}, and the match did not end.")
        return self.eyes.unknown("The match stands still behind a screen without a name.", picture)

    def _note(self, running: Running, text: str) -> None:
        """Add a note for the line, and store it, so that a stop in between does not lose it."""
        if text not in running.notes:
            running.notes.append(text)
            self.store.remember(running)

    def finish(self, running: Running) -> dict[str, object]:
        """Leave the map, store the raw files, compare who won, and return the line of the match."""
        try:
            page = self._read_page(running)
        except GameGoneError as reason:
            # The match is over. Its two files can still agree on who won.
            self._note(running, f"The last page was not seen. {reason}")
            page = None
        content = self.store.kept(running, "state.xsdat")
        if content is None:
            content = self.store.keep(running, "state.xsdat", self._state_file())
        found = state.read(content)
        recorded = self._keep_recording(running)
        sources = {"script": found.winner, "recording": recorded.winner if recorded else None, "page": page}
        if (found.missing and self.batch.state_each_second) or found.cut:
            self._note(running, f"The file of the script misses {found.missing} s{', and is cut' * found.cut}.")
        if recorded and not self._ends_together(recorded, found):
            self._note(running, f"The recording ends at {recorded.milliseconds} ms.")
        ended, result = self._outcome(running, found, recorded, sources, full=len(content) > state.FULL)
        line = self._line(running, found, ended=ended, result=result, sources=sources if ended != "time limit" else {})
        return line | ({"computer_orders": recorded.computer_orders} if recorded else {})

    @staticmethod
    def _ends_together(recorded: recording.Recording, found: state.State) -> bool:
        return abs(recorded.milliseconds / 1000 - max(found.seconds, default=0)) <= _LATE_SECONDS

    def _outcome(
        self,
        running: Running,
        found: state.State,
        recorded: recording.Recording | None,
        sources: dict[str, int | None],
        *,
        full: bool,
    ) -> tuple[str, int | str | None]:
        """Return how the match ended, and its result."""
        most = self.batch.most_computer_orders
        if most is not None and recorded and recorded.computer_orders > most:
            # This comes first: whatever else is wrong with the match, these orders were given.
            self._note(
                running,
                f"The computer players gave {recorded.computer_orders} orders to units. The batch allows {most}.",
            )
            return COMPUTER_ORDERS, "void"
        if not found.ended:
            self._note(running, f"The file of the script does not reach the end of the match.{' It is full.' * full}")
            return "incomplete", "void"
        if most is not None and not (recorded and recorded.complete and self._ends_together(recorded, found)):
            self._note(running, "Only a whole recording can show that the computer players gave no more orders.")
            return "incomplete", "void"
        if found.limit_reached:
            # The script had to name a winner to end the match. That is not a win.
            return "time limit", "draw"
        others = {winner for winner in (sources["recording"], sources["page"]) if winner}
        if others == {found.winner}:
            return "win", found.winner
        self._note(running, "The sources name different winners." if others else "Only the script names a winner.")
        return "sources disagree", "void"

    def _read_page(self, running: Running) -> int | None:
        """Name the winner on the last page. A stopped runner may have stored that page already."""
        if self.store.kept(running, _LAST_PAGE) is None:
            screen = self.eyes.wait_for("ended", "statistics", "menu", "lobby", seconds=60)
            if screen == "ended":
                self._keep_picture(running, "end.png")
                self.eyes.press("leave-map", "ended")
                screen = self._after_the_end()
            if screen != "statistics":
                self._note(running, "The page with the statistics was gone.")
                return None
            self._keep_picture(running, _LAST_PAGE)
        with Image.open(io.BytesIO(self.store.kept(running, _LAST_PAGE) or b"")) as picture:
            return winner_on_page(picture.convert("RGB"))

    def _after_the_end(self) -> str:
        try:
            return self.eyes.wait_for("statistics", seconds=60)
        except UnknownScreenError as reason:
            if self.eyes.references.screen(self.game.picture()) != "ended":
                raise
            raise GameGoneError("The page with the end of the match stays after the click.") from reason

    def _keep_picture(self, running: Running, name: str) -> None:
        content = io.BytesIO()
        self.game.picture().save(content, "PNG")
        _ = self.store.keep(running, name, content.getvalue())

    def _keep_recording(self, running: Running) -> recording.Recording | None:
        """Store the new recording once the game has written it to its end."""
        stored = self.store.kept(running, "match.aoe2record")
        if stored is not None:
            return recording.read(stored)
        until = self.game.seconds() + _FILE_SECONDS
        while True:
            files = self.game.names(_RECORDINGS)
            new = [name for name in files if name.endswith(".aoe2record") and name not in running.recordings_before]
            content = self.game.get(f"{_RECORDINGS}/{new[0]}") if len(new) == 1 else None
            try:
                found = recording.read(content) if content else None
            except recording.RecordingError:
                _ = self.store.keep(running, "match.aoe2record", content or b"")
                raise
            late = self.game.seconds() > until
            if content and found and (found.complete or late):
                _ = self.store.keep(running, "match.aoe2record", content)
                if not found.complete:
                    self._note(running, "The recording has no end.")
                return found
            if late:
                self._note(running, f"There are {len(new)} new recordings, and none was stored.")
                return None
            self.game.wait(1)

    def void(self, running: Running, ended: str, note: str) -> dict[str, object]:
        """Return the line of a match that does not count, with what is left of it."""
        self._note(running, note)
        found = state.read(b"")
        try:
            content = self._state_file()
        except GameGoneError:
            content = None
        if content:
            content = self.store.keep(running, "state.xsdat", content)
            with contextlib.suppress(state.StateError):  # That may be the reason why the match does not count.
                found = state.read(content)
        return self._line(running, found, ended=ended, result="void", sources={})

    def _line(
        self,
        running: Running,
        found: state.State,
        *,
        ended: str,
        result: int | str | None,
        sources: dict[str, int | None],
    ) -> dict[str, object]:
        batch, own = self.batch, self.batch.own_files
        return {
            "plan": running.commit,
            "batch": running.batch,
            "game": "aoe2-de",
            "build": running.build,
            "players": [
                {"name": player.ai, "version": version}
                for player, version in zip(batch.players, running.versions, strict=True)
            ],
            "map": {"name": MAP_NAME, "sha256": running.map_sha256},
            "settings": {
                "map_file" if batch.map in batch.own_files else "map_of_the_game": batch.map,
                "script_sha256": running.script_sha256,
                "runner": running.runner,
                "civilizations": ", ".join(player.civilization for player in batch.players),
                "difficulty": batch.difficulty,
                "speed": batch.speed,
                "time_limit": batch.time_limit,
                "size": "Tiny (2 player)",
                "victory": "Conquest",
                "resources": "Standard",
                "population": 200,
                "reveal": "Normal",
                "cheats": False,
                **({} if batch.state_each_second else {"state_each_second": False}),
            },
            "seed": found.start.seed if found.start else None,
            "result": result,
            "seconds": max(found.seconds, default=0),
            "ended": ended,
            "sources": sources,
            "started": running.started,
            "finished": now().isoformat(),
            "notes": running.notes,
            "files": self.store.hashes(running),
            **({"own_files": {path: sha256(content) for path, content in own.items()}} if own else {}),
        }
