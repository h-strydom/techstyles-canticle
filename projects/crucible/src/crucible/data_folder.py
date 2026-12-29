"""Where Crucible keeps what it writes for the player, such as the save."""

import sys
from pathlib import Path


def find() -> Path:
    """Return the folder of this user. It may not exist yet."""
    local = ("AppData", "Local") if sys.platform == "win32" else (".local", "share")
    return Path.home().joinpath(*local, "crucible")
