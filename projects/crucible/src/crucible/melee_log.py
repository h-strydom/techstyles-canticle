"""What of the Grand Melee goes into the log: the save that is opened, what changes in it, and each battle's files."""

import atexit
import contextlib
import json
import time
from dataclasses import asdict, fields
from pathlib import Path
from typing import cast, final

import logbook
from crucible.melee.model import Rolled
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.run.model import Run

# Told by events of their own, or too long for a line.
_OWN_EVENTS = ("current", "previous", "playing", "battles", "played", "run")


def _whole(value: object) -> logbook.Whole:
    return logbook.Whole(json.dumps(value, default=str, separators=(",", ":")))


_EVERY = 30.0  # seconds between two copies of a report that the game keeps writing


@final
class _Reports:
    """The report of the battle that is out: its first one, and always the latest."""

    def __init__(self) -> None:
        self._waiting: tuple[Path, bytes] | None = None
        self._written = 0.0

    def take(self, mark: int, content: bytes, at_once: bool) -> None:
        folder = logbook.beside(f"battle-{mark}")
        if folder is None:
            return
        first = folder / "report-first.xsdat"
        if not first.exists():
            with contextlib.suppress(OSError):
                _ = first.write_bytes(content)
            at_once = True
        self._waiting = folder / "report.xsdat", content
        if at_once or time.monotonic() - self._written >= _EVERY:
            self.write()

    def write(self) -> None:
        if self._waiting:
            target, content = self._waiting
            with contextlib.suppress(OSError):
                _ = target.write_bytes(content)
            self._waiting, self._written = None, time.monotonic()


_REPORTS = _Reports()


def report(mark: int, content: bytes, at_once: bool) -> None:
    """Keep what the game wrote, as it was read."""
    _REPORTS.take(mark, content, at_once)


def end() -> None:
    """Write the latest report that still waits. The program does this by itself when it ends."""
    _REPORTS.write()


_ = atexit.register(end)  # after the log's own, so it runs before the last copy


def opened(path: Path, save: Save, problem: str) -> None:
    """Say which save is opened, without all that it holds."""
    logbook.event(
        "save opened",
        file=path.name,
        rolls=save.rolls,
        battles=len(save.battles),
        won=save.won,
        lost=save.lost,
        civ=save.mixing.civ,
        mark=save.mark,
        problem=problem,
    )


def _run_changed(before: Run | None, after: Run | None) -> None:
    """Say what of the run changed: what was rolled, whole, and each choice."""
    if after is None:
        logbook.event("run ended", theme=before.theme if before else "")
        return
    if before is None or before.seed != after.seed:
        logbook.event("run rolled", seed=after.seed, theme=after.theme, rolled=_whole(asdict(after)))
        return
    for name in (each.name for each in fields(Run)):
        had = cast("object", getattr(before, name))
        has = cast("object", getattr(after, name))
        if had != has:
            logbook.event("run changed", field=name, before=_whole(had), now=_whole(has))


def changed(before: Save, after: Save) -> None:
    """Say what of the save changed: pay, purchases, swaps."""
    if before.run != after.run:
        _run_changed(before.run, after.run)
    for each in fields(Save):
        had = cast("object", getattr(before, each.name))
        has = cast("object", getattr(after, each.name))
        if each.name not in _OWN_EVENTS and had != has:
            logbook.event("save changed", field=each.name, before=had, now=has)


def rolled(found: Rolled) -> None:
    """Keep a roll whole."""
    logbook.event("roll", seed=found.seed, rolled=_whole(asdict(found)))


def going_out(mark: int, found: Rolled, mine: Yours, save: Path) -> None:
    """Keep what a battle is made of, and the save before it."""
    logbook.event("battle goes out", mark=mark, seed=found.seed, mine=_whole(asdict(mine)))
    if folder := logbook.beside(f"battle-{mark}"):
        plan = {"mark": mark, "rolled": asdict(found), "mine": asdict(mine)}
        with contextlib.suppress(OSError):
            _ = (folder / "plan.json").write_text(json.dumps(plan, default=str, indent=1), encoding="utf-8")
    logbook.copy(save, f"battle-{mark}", "save-before.json")


def settled(mark: int, won: bool, rewards: object, save: Path) -> None:
    """Keep how a battle was paid, and the save after it."""
    logbook.event("battle paid", mark=mark, won=won, rewards=rewards)
    logbook.copy(save, f"battle-{mark}", "save-after.json")
