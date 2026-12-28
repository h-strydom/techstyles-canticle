"""Starts Crucible. The packed program starts here too, so the imports name the package."""

import argparse
import importlib
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from crucible import data_folder, only_one, window
from crucible.game_folder import Profile
from crucible.session import SCENARIO, Session


def self_test() -> int:
    """Make a battle in an empty folder, and on Windows load the parts of the window. It opens nothing, needs no game.

    The packed program runs this to show that it brought all its files. 0 means yes.
    """
    with tempfile.TemporaryDirectory() as folder:
        written = Profile(Path(folder)).scenario(SCENARIO)
        written.parent.mkdir(parents=True)
        if Session(Path(folder)).play().error or not written.is_file():
            return 1
    # On Windows this also loads .NET and the parts of WebView2, which the window is made of.
    windows = ("webview.platforms.winforms",) if sys.platform == "win32" else ()
    for name in windows:
        _ = importlib.import_module(name)
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible", description=__doc__)
    _ = parser.add_argument("--profile", type=Path, help="the folder of the player: Games/.../<a long number>")
    _ = parser.add_argument("--self-test", action="store_true", help="check the program itself, and leave")
    found = parser.parse_args(arguments)
    if cast("bool", found.self_test):
        return self_test()
    try:
        with only_one.held(data_folder.find()):
            window.show(cast("Path | None", found.profile))
    except only_one.AlreadyRunningError as error:
        window.say(str(error))
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
