"""The command `matches`."""

import argparse
import json
import math
import sys
import time
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path
from typing import cast

from matches.batch import BatchStoppedError, Runner
from matches.desktop import Desktop, SettingsError, read_settings
from matches.game import Game, GameGoneError, OtherWindowError, UnreachableError
from matches.lobby import Eyes, UnknownScreenError
from matches.match import Match, PauseError, WrongMatchError
from matches.pictures import MissingReferenceError, References
from matches.plan import LONGEST, PlanError, last_commit, read
from matches.recording import RecordingError
from matches.script import install, map_text, script_text
from matches.state import StateError
from matches.state import read as read_state
from matches.store import Store, StoreError

SETTINGS = Path("~/.config/canticle/matches.json")
STOPPED = (
    *(BatchStoppedError, GameGoneError, MissingReferenceError, PlanError, RecordingError, SettingsError),
    *(OtherWindowError, StateError, StoreError, UnknownScreenError, UnreachableError, WrongMatchError),
    OSError,  # such as a full disk
)
_REFUSED, _PAUSED, _INTERRUPTED = 2, 3, 130


class _Options(argparse.Namespace):
    what: str = ""
    batch: Path = Path()
    file: Path = Path()
    names: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    settings: Path = SETTINGS
    minutes: float | None = None


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="matches", description="Matches between two computer players in AoE2 DE.")
    _ = parser.add_argument("--settings", type=Path, default=SETTINGS, help="the local file on how to reach the game")
    commands = parser.add_subparsers(dest="what", required=True)
    run = commands.add_parser("run", help="play the matches of a committed batch, or go on with it")
    _ = run.add_argument("batch", type=Path)
    _ = run.add_argument("--minutes", type=float, help="stop after this time. The same command goes on")
    _ = commands.add_parser("install", help="put our map into the game, so that it can be chosen by hand")
    records = commands.add_parser("records", help="print what the script of a test recorded, one line for each record")
    _ = records.add_argument("file", type=Path, help="the file ...-state.xsdat of a match")
    learn = commands.add_parser("learn", help="store parts of the screen that the game shows now as references")
    _ = learn.add_argument("names", nargs="+", metavar="name", help="a screen, or a field and its text: ai-1=AI")
    return parser.parse_args(arguments, _Options())


def _say(text: str) -> None:
    print(f"{time.strftime('%H:%M:%S')} {text}", flush=True)


def _plain(value: object) -> object:
    """JSON has no word for a number such as NaN, so it becomes null."""
    if isinstance(value, tuple):
        return [_plain(each) for each in cast("tuple[object, ...]", value)]
    return None if isinstance(value, float) and not math.isfinite(value) else value


def _print_records(path: Path) -> int:
    found = read_state(path.read_bytes())
    for record in found.records:
        print(json.dumps(asdict(record) | {"values": _plain(record.values)}, ensure_ascii=False, allow_nan=False))
    if found.cut:
        print(f"{path.name} is cut in the middle of a record. What came after is missing.", file=sys.stderr)
    return 0


def _runner_version() -> str:
    package = Path(__file__).parents[2]
    return last_commit(package.parent, package.name)


def _run(options: _Options, game: Game, store: Store, references: References) -> int:
    until = time.monotonic() + options.minutes * 60 if options.minutes else None
    match = Match(
        game=game,
        eyes=Eyes(game, references, store.pictures()),
        store=store,
        batch=read(options.batch),
        runner=_runner_version(),
        say=_say,
        time_is_over=lambda: until is not None and time.monotonic() > until,
    )
    try:
        done = Runner(match, _say).run()
    except PauseError:
        done = False
    if not done:
        _say("The time is over. The same command goes on.")
        return _PAUSED
    _say("The batch is done.")
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command.

    Returns:
        0 when all went well, 2 when a person has to look, 3 when the time of `--minutes` was over first, and 130 when
        somebody stopped it.
    """
    options = _options(arguments)
    try:
        if options.what == "records":
            return _print_records(options.file)
        settings = read_settings(options.settings.expanduser())
        game, folder = Desktop(settings), Path(settings["store"])
        references = References(folder / "references")
        store = Store(folder)
        with store.alone():
            if options.what == "run":
                return _run(options, game, store, references)
            if options.what == "install":
                own_map = map_text("Arabia")
                _ = install(game, own_map, script_text(LONGEST, own_map))
                return 0
            picture = game.picture()
            for name in options.names:
                print(references.learn(name, picture))
    except STOPPED as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return _REFUSED
    except KeyboardInterrupt:
        print("Stopped by hand. The match goes on, and so does the same command.", file=sys.stderr)
        return _INTERRUPTED
    return 0
