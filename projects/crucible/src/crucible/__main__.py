"""Starts Crucible. The packed program starts here too, so the imports name the package."""

import argparse
import importlib
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import cast

import logbook
from crucible import data_folder, only_one, release, window
from crucible.civs.load import BadDataError
from crucible.game_folder import Profile
from crucible.screen import start
from crucible.session import SCENARIO, Session


def packed() -> bool:
    """Say whether this is the one packed file."""
    return bool(getattr(sys, "frozen", False))


def self_test() -> int:
    """Make a battle in an empty folder, and on Windows load the parts of the window. It opens nothing, needs no game.

    The packed program runs this to show that it brought all its files. 0 means yes.
    """
    with tempfile.TemporaryDirectory() as folder:
        written = Profile(Path(folder)).scenario(SCENARIO)
        written.parent.mkdir(parents=True)
        if Session(Path(folder)).play().error or not written.is_file():
            return 1
        if packed() and not (window.SCREENS.is_file() and start.results_folder().is_file()):
            return 1
        _ = start.desk(Path(folder), Path(folder)).home()
    # On Windows this also loads .NET and the parts of WebView2, which the window is made of.
    windows = ("webview.platforms.winforms",) if sys.platform == "win32" else ()
    for name in windows:
        _ = importlib.import_module(name)
    return 0


def build_screens() -> bool:
    """Build the screens from their source, so that a run from the repository never shows old ones."""
    return packed() or subprocess.run(["uv", "run", "pages"], cwd=start.results_folder(), check=False).returncode == 0


def _version() -> str:
    return release.packed_name() if packed() else logbook.version(start.results_folder())


def _open(profile: Path | None, sample: Path | None, *, trial: bool) -> int:
    if trial:
        window.show_trial(profile)
        return 0
    if not build_screens():
        window.say("The screens could not be built. The console says why.")
        return 2
    try:
        desk = start.desk(profile, data_folder.find(), sample, _version(), start.SETTLED)
    except (BadDataError, OSError, ValueError, KeyError) as error:
        logbook.failure("cannot read its data", error)
        window.say(f"Crucible cannot read {sample or 'its own data'}: {error}")
        return 2
    window.show(desk)
    return 0


def logs_folder() -> Path:
    """Give where the logs are written: in the repository, or with the save when packed."""
    return data_folder.find() / "logs" if packed() else start.results_folder() / "logs"


def run() -> int:
    """Start the log of this start, then the program."""
    words = tuple(sys.argv[1:])
    if "--self-test" not in words:
        _ = logbook.start("crucible", logs_folder(), _version(), words=words)
        logbook.event("folders", data=data_folder.find(), packed=packed())
    code = main()
    logbook.event("exit", code=code)
    return code


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible", description=__doc__)
    _ = parser.add_argument("--profile", type=Path, help="the folder of the player: Games/.../<a long number>")
    _ = parser.add_argument("--sample", type=Path, metavar="POOL", help="try the screens with made-up data")
    _ = parser.add_argument("--trial", action="store_true", help="the small first window: one battle to the game")
    _ = parser.add_argument("--self-test", action="store_true", help="check the program itself, and leave")
    found = vars(parser.parse_args(arguments))
    if cast("bool", found["self_test"]):
        return self_test()
    profile, sample = cast("Path | None", found["profile"]), cast("Path | None", found["sample"])
    try:
        with only_one.held(data_folder.find()):
            return _open(profile, sample, trial=cast("bool", found["trial"]))
    except only_one.AlreadyRunningError as error:
        window.say(str(error))
        return 3


if __name__ == "__main__":
    sys.exit(run())
