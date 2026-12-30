"""Sees whether the game runs. A change of its mods while it runs can end it with an error."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

GAME = b'"aoe2de'  # AoE2DE_s.exe of Steam, and the other names of the game begin like this.


def _task_list() -> bytes | None:
    """List the programs that run on Windows. Nothing when Windows does not say."""
    if sys.platform != "win32":
        return b""
    program = Path(os.environ.get("SYSTEMROOT", r"C:\Windows"), "System32", "tasklist.exe")
    try:
        return subprocess.run([program, "/FO", "CSV", "/NH"], capture_output=True, check=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None


def game_runs(listing: Callable[[], bytes | None] = _task_list) -> bool | None:
    """Say whether the game runs.

    Args:
        listing: gives the list of programs, or nothing when Windows does not say.

    Returns:
        Nothing when that cannot be seen.
    """
    found = listing()
    return None if found is None else GAME in found.lower()
