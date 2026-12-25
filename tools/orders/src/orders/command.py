"""The command `orders`: starts the courier on the computer of the game."""

import argparse
import shlex
import subprocess
import sys
from collections.abc import Sequence
from importlib.resources import files
from pathlib import Path

from matches.command import SETTINGS
from matches.desktop import SettingsError, read_settings


class _Options(argparse.Namespace):
    seconds: float = 0
    think: float = 0
    settings: Path = SETTINGS


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command. It ends by itself four minutes after the last match.

    Returns:
        0 when all went well, and 2 when the courier could not run.
    """
    parser = argparse.ArgumentParser(
        prog="orders", description="Answers the state of a script in the game with orders."
    )
    _ = parser.add_argument("--seconds", type=float, default=1800, help="stop after this time in any case")
    _ = parser.add_argument("--think", type=float, default=50, help="milliseconds on the clock before each answer")
    _ = parser.add_argument("--settings", type=Path, default=SETTINGS, help="the local file on how to reach the game")
    options = parser.parse_args(arguments, _Options())
    try:
        settings = read_settings(options.settings.expanduser())
    except SettingsError as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 2
    folder = shlex.quote(f"{settings['user_folder']}/profile")
    script = f"exec python3 - {folder} {options.seconds} {options.think}"
    source = (files("orders") / "courier.py").read_bytes()
    done = subprocess.run([*settings["run"], script], input=source, check=False)
    return 0 if done.returncode == 0 else 2
