"""A bug of the installer is one line for the player, and its traceback goes into a file for whoever mends it."""

import tempfile
import traceback
from pathlib import Path

LOG = "canticle-install-error.log"


def logged(problem: Exception) -> str:
    """Save the traceback, and return the line that says so."""
    log = Path(tempfile.gettempdir()) / LOG
    _ = log.write_text("".join(traceback.format_exception(problem)), encoding="utf-8")
    what = " ".join(f"{type(problem).__name__}: {problem}".split())
    return f"Not installed: the installer has a bug ({what}). Send this file to whoever mends it: {log}"
