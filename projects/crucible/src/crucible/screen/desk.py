"""All saves of the player, and the one that is open.

Each save that is open has a table of its own, with its own wait for the game, so that a result can only be paid to
the save whose battle it is. The game has one place for a battle: a save whose battle runs keeps it until it has its
result or is given up.
"""

import threading
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import final

from crucible.achievements.held import accept
from crucible.feats import pay
from crucible.melee.save import Save
from crucible.mixing.model import FIRST, Mixing
from crucible.run.rules import Rules
from crucible.saves import transfer
from crucible.saves.shelf import Shelf
from crucible.screen import choose, feats, shown
from crucible.screen.melee import Melee
from crucible.screen.run import RunTable
from crucible.screen.values import Export, FeatsPage, Home, Match, SaveLine

Open = Callable[[Path], Melee]
Check = Callable[[Save], None]  # raises one of `save_file.DAMAGE` for a save that no screen could show


def _now() -> str:
    return datetime.now(UTC).isoformat()


@final
class Desk:
    """The home page, and the table of the save that is open."""

    def __init__(
        self, shelf: Shelf, table: Open, rows: shown.Rows, *, sample: bool = False, rules: Rules | None = None
    ) -> None:
        """Take the saves. The one save of before becomes the first, and old deleted ones go."""
        self._shelf, self._table, self._rows, self._sample = shelf, table, rows, sample
        self._tables: dict[str, Melee] = {}
        self._rules, self._runs = rules, dict[str, RunTable]()
        self._current = ""
        self._lock = threading.RLock()  # the window calls from a thread of its own for each call
        self._said = ""
        try:
            shelf.adopt()
        except OSError as error:
            self._said = f"Your save could not be moved to the other saves, and is still where it was: {error}"
        shelf.sweep()

    def _of(self, name: str) -> Melee:
        if name not in self._tables:
            self._tables[name] = self._table(self._shelf.path(name))
        return self._tables[name]

    def table(self) -> Melee:
        """Give the table of the open save.

        Raises:
            KeyError: no save is open.
        """
        with self._lock:
            return self._of(self._current)

    def _run_of(self, name: str) -> RunTable:
        if name not in self._runs:
            if self._rules is None:
                raise KeyError("There are no rules of a run.")
            self._runs[name] = RunTable(self._of(name), self._rules, sample=self._sample)
        return self._runs[name]

    def run(self) -> RunTable:
        """Give the Crucible of the open save.

        Raises:
            KeyError: no save is open, or there are no rules of a run.
        """
        with self._lock:
            return self._run_of(self._current)

    def play_run(self) -> Match:
        """Take the battle of the run of the open save into the game, unless the battle of another save runs."""
        with self._lock:
            return self._alone(self.run().play, crucible=True)

    def feats(self) -> FeatsPage:
        """Give the Feats page of the open save."""
        with self._lock:
            return feats.page(self.table().kept())

    def claim(self, feat: str) -> FeatsPage:
        """Pay what waits for this feat, or accept this achievement, and give the page."""
        with self._lock:
            save, _ = self.table().change(lambda save: pay.claim(accept(save, feat), feat))
            return feats.page(save)

    def _save(self, name: str) -> tuple[Save | None, str]:
        if name in self._tables:
            return self._tables[name].kept(), ""
        found = self._shelf.read(name)
        return found.save, found.problem

    def _lines(self) -> list[tuple[str, SaveLine]]:
        """Give each save with the time that orders it, the last played first."""
        lines: list[tuple[str, SaveLine]] = []
        for name in self._shelf.names():
            save, problem = self._save(name)
            if save:
                try:
                    lines.append((save.played, self._rows.line(name, save)))
                    continue
                except (ValueError, KeyError, IndexError, TypeError):
                    problem = "The file is damaged."
            lines.append(("", shown.broken(name, problem)))
        by_name = sorted(lines, key=lambda each: each[1].name)  # two that were played at one time go by name
        return sorted(by_name, key=lambda each: each[0], reverse=True)

    def _settle(self) -> None:
        """Take the results of battles that are out, so that each row shows what its save holds."""
        for name in self._shelf.names():
            save, _ = self._save(name)
            if save and save.playing:
                _ = self._of(name).match()

    def home(self, said: str = "", *, opened: bool = False, added: bool = False) -> Home:
        """Give the home page. `said` is told to the player once."""
        with self._lock:
            self._settle()
            lines = [line for _, line in self._lines()]
            last = next((line.id for line in lines if not line.problem), "")
            said, self._said = said or self._said, ""
            return Home(self._sample, tuple(lines), last, opened, added, said)

    def _names(self) -> set[str]:
        return {line.name for _, line in self._lines()}

    def new_game(self, civ: str = FIRST) -> Home:
        """Start a save with this civilization, and open it."""
        with self._lock:
            if civ not in choose.civs():
                return self.home(f"There is no civilization of the name {civ}.")
            save = Save(mixing=Mixing(civ=civ, main=civ), name=shown.free_name(civ, self._names()))
            try:
                return self.open(self._shelf.add(save))
            except OSError as error:
                return self.home(f"The new save could not be written: {error}")

    def open(self, name: str) -> Home:
        """Open a save, which makes it the one that Continue opens."""
        with self._lock:
            save, problem = self._save(name) if name in self._shelf.names() else (None, "It is not there any more.")
            if save is None:
                return self.home(f"This save cannot be opened. {problem}")
            table = self._of(name)
            _ = table.label(table.kept().name, _now())
            table.draw_owed()
            self._current = name
            return self.home(opened=True)

    def rename(self, name: str, wanted: str) -> Home:
        """Give a save another name. An empty one changes nothing."""
        with self._lock:
            wanted = shown.clean_name(wanted)
            said = ""
            if wanted and name in self._shelf.names() and self._save(name)[0]:
                table = self._of(name)
                said = table.label(wanted, table.kept().played)
            return self.home(said)

    def delete(self, name: str) -> Home:
        """Move a save to the recycle folder."""
        with self._lock:
            try:
                self._shelf.recycle(name)
            except KeyError:
                return self.home()
            except OSError as error:
                return self.home(f"The save could not be deleted: {error}")
            _ = self._tables.pop(name, None)
            _ = self._runs.pop(name, None)
            if self._current == name:
                self._current = ""
            return self.home()

    def export(self, name: str) -> Export:
        """Give a save as a text, to put on the clipboard. Without one, `said` says why."""
        with self._lock:
            save = self._save(name)[0] if name in self._shelf.names() else None
            if save is None:
                return Export("", "This save cannot be read, so it cannot be exported.")
            try:
                return Export(transfer.export(save), "")
            except transfer.RefusedError as error:
                return Export("", str(error))

    def file_name(self, name: str) -> str:
        """Give the name that the file of an export is offered under, without a sign that a computer refuses."""
        with self._lock:
            save = self._save(name)[0] if name in self._shelf.names() else None
            return shown.file_stem(self._rows.name(save) if save else "") + transfer.ENDING

    def export_to(self, name: str, path: Path | None) -> Home:
        """Write the export of a save into the file that the player named, or say that none was."""
        with self._lock:
            made = self.export(name)
            if not made.text:
                return self.home(made.said)
            if path is None:
                return self.home("No file was written.")
            try:
                _ = path.write_text(made.text, encoding="ascii")
            except OSError as error:
                return self.home(f"The file could not be written: {error}")
            return self.home(f"Written to {path.name}.")

    def import_text(self, text: str) -> Home:
        """Add the save of a text. No save is ever replaced."""
        with self._lock:
            try:
                save, left_out = transfer.taken(text)
                name = shown.free_name(shown.clean_name(save.name) or self._rows.civ(save), self._names())
                save = replace(save, name=name, played=shown.past(save.played))
                self._rows.check(save)
                _ = self._shelf.add(save)
            except transfer.RefusedError as error:
                return self.home(str(error))
            except OSError as error:
                return self.home(f"The save could not be written: {error}")
            except (ValueError, KeyError, IndexError, TypeError):
                return self.home(transfer.DAMAGED)
            return self.home(f"Added {name}. {left_out}".rstrip(), added=True)

    def import_file(self, path: Path | None) -> Home:
        """Add the save of a file that the player chose."""
        if path is None:
            return self.home()
        try:
            with path.open("rb") as file:
                content = file.read(transfer.MAX_TEXT + 1)
        except OSError as error:
            return self.home(f"The file cannot be opened: {error}")
        return self.import_text(content.decode("ascii", errors="replace"))

    def play(self) -> Match:
        """Take the battle of the open save into the game, unless the battle of another save runs.

        A battle of another save that the game never started gives its place up: the game could not start it any more.
        """
        with self._lock:
            return self._alone(self.table().play, crucible=False)

    def _alone(self, play: Callable[[], Match], *, crucible: bool) -> Match:
        """Play a battle of the open save, as the game has one place for one.

        Each battle that is out is asked about first, so that a result is paid before anything takes its place. One
        that the game reports keeps it, and one that it never reported gives it up to the new one.
        """
        table = self.table()
        waiting: list[Callable[[], Match]] = []  # what gives up the places of other saves
        for name in self._shelf.names():
            save, _ = self._save(name)
            if name == self._current or not (save and (save.playing or (save.run and save.run.mark))):
                continue
            out = self._of(name) if save.playing else self._run_of(name)
            state = out.match().state
            if state in ("playing", "void"):
                said = f'A battle of "{self._rows.name(save)}" is still out. Open that save, and finish it first.'
                return Match("refused", sample=self._sample, title="Not now", lines=(said,))
            if state == "waiting":
                waiting.append(out.drop)
        before = table.kept()
        take_back = self._give_up_beside(crucible=crucible)
        found = play()
        after = table.kept()
        old = before.run.mark if crucible and before.run else before.mark
        new = (after.run.mark if after.run else 0) if crucible else after.mark
        if new not in (0, old):  # a battle was written
            for drop in waiting:
                _ = drop()
        elif take_back:  # nothing was, so the battle that waited still does
            take_back()
        return found

    def _give_up_beside(self, *, crucible: bool) -> Callable[[], None] | None:
        """Give up the other kind of battle of the open save, if the game never reported it.

        Give what takes it back again, or nothing if nothing was given up.
        """
        table = self.table()
        before = table.kept()
        if not (before.playing if crucible else before.run and before.run.mark):
            return None
        out = table if crucible else self.run()
        if out.match().state != "waiting":
            return None
        playing, mark = before.playing, before.run.mark if before.run else 0

        def put(*, out_again: bool) -> None:
            def written(save: Save) -> Save:
                if crucible:
                    return replace(save, playing=playing if out_again else None)
                return replace(save, run=replace(save.run, mark=mark if out_again else 0)) if save.run else save

            _ = table.change(written)

        put(out_again=False)
        return lambda: put(out_again=True)
