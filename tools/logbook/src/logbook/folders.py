"""Where the logs are written, and where their copies go. The one setting stands in the player's own folder."""

import sys
import threading
from pathlib import Path

SETTING = "log-folder.txt"


def setting_file() -> Path:
    """Give the file that names the folder for the copies. An update of the repository never touches it."""
    local = ("AppData", "Local") if sys.platform == "win32" else (".local", "share")
    return Path.home().joinpath(*local, "canticle", SETTING)


def shared() -> Path | None:
    """Give the folder that the copies go to, or nothing when none was chosen."""
    try:
        said = setting_file().read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None
    return Path(said) if said else None


def choose(folder: Path | None) -> None:
    """Keep the folder for the copies, or with nothing go back to the logs of the program alone."""
    file = setting_file()
    if folder is None:
        file.unlink(missing_ok=True)
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    _ = file.write_text(f"{folder}\n", encoding="utf-8")


def _try_write(folder: Path) -> str:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / "canticle-write-test"
        _ = probe.write_text("test\n", encoding="utf-8")
        probe.unlink()
    except OSError as error:
        return str(error)
    return ""


def can_write(folder: Path, patience: float = 30.0) -> str:
    """Try to write into a folder. Give why it cannot be done, or nothing. A folder that hangs counts as one."""
    found: list[str] = []
    worker = threading.Thread(target=lambda: found.append(_try_write(folder)), daemon=True)
    worker.start()
    worker.join(patience)
    return found[0] if found else f"it gave no answer within {patience:g} seconds"
