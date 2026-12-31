"""Where the logs of the programs are, and the one setting of them."""

from pathlib import Path

from canticle.options import TYPED
from logbook.folders import can_write, choose, shared
from ror_missions.news import ROOT

LOGS = ROOT / "logs"


def logs(folder: str = "") -> int:
    """Say where the logs go, after changing it if a folder is named. "default" leaves only those in the repository."""
    if folder == "default":
        choose(None)
    elif folder:
        wanted = Path(folder).expanduser().absolute()
        if why := can_write(wanted):
            print(f"Not changed, as nothing can be written into {wanted}: {why}")
            return 2
        choose(wanted)
    print(f"Logs are written to {LOGS}, the newest at the end of the list.")
    copies = shared()
    if not copies:
        print(f"No copy goes anywhere else. To have one: {TYPED} logs FOLDER")
        return 0
    why = can_write(copies)
    print(
        f"A copy goes to a folder of its own in {copies}. "
        + (f"It cannot be written now: {why}" if why else "It can be written.")
    )
    return 0
