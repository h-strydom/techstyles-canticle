"""The campaigns that are published on the mod site. `git take` leaves them to the player: it only says what to do.

live.json is the list. A newly published campaign is one more entry there.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from ror_missions.installed import inspect, names_of

LIST = Path(__file__).with_name("live.json")
REMOVE = 'uv run --package ror-missions ror-missions install --remove --only "{title}"'
STILL_LOCAL = "{title} is published now, and you still have the local version. {remove} {online}"
TWICE = "You are subscribed already; until you remove the local one, the game lists it twice."
ONLINE = "Get it online: {address} (Subscribe)."


@dataclass(frozen=True)
class Live:
    campaign: str
    number: int
    title: str
    address: str


def live_campaigns() -> list[Live]:
    entries = cast("list[dict[str, str | int]]", json.loads(LIST.read_text(encoding="utf-8")))
    return [
        Live(str(each["campaign"]), int(each["number"]), str(each["title"]), str(each["address"])) for each in entries
    ]


def _subscribed(mods: Path, number: int) -> bool:
    """Say whether the game has the mod of this number. It calls the folder `<number>_<title>`."""
    return any(folder.is_dir() for folder in (mods / "subscribed").glob(f"{number}_*"))


def _local(mods: Path, title: str) -> Path | None:
    folders = (mods / "local" / name for name in names_of(title))
    return next((folder for folder in folders if os.path.lexists(folder)), None)


def _removal(folder: Path, title: str) -> str:
    # `--remove` leaves a folder without our mark alone, so it would be no advice for one.
    if inspect(folder, None) is None:
        return f"Remove it: delete the folder {folder}."
    return f"Remove it: {REMOVE.format(title=title)}"


def _reminder(mods: Path, live: Live, *, named: bool) -> str | None:
    local, subscribed = _local(mods, live.title), _subscribed(mods, live.number)
    online = ONLINE.format(address=live.address)
    if local is None:
        return None if subscribed or named else f"{live.title} is published now. {online}"
    if named and not subscribed:  # A version that is not published yet, installed to be tried.
        return None
    remove = _removal(local, live.title)
    return STILL_LOCAL.format(title=live.title, remove=remove, online=TWICE if subscribed else online)


def reminders(mods: Path, published: list[Live], *, named: bool) -> list[str]:
    """Say what the player has to do about published campaigns. `named` is an install of one campaign by hand."""
    found = (_reminder(mods, live, named=named) for live in published)
    return [line for line in found if line]
