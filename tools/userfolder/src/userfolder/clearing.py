"""Moves what was found into a new dated folder. Nothing is deleted."""

import shutil
from datetime import datetime
from pathlib import Path

from userfolder.bank import Profile
from userfolder.bankfile import bank_file, save
from userfolder.items import Item
from userfolder.marker import campaign_of
from userfolder.record import BEFORE, HOME, Moved
from userfolder.removed import keep_out, taken_out


def _new_folder(profile: Path, now: datetime) -> Path:
    base = profile / HOME
    stamp = now.strftime("%Y-%m-%d_%H%M%S")
    folder, number = base / stamp, 1
    while folder.exists():
        number += 1
        folder = base / f"{stamp}-{number}"
    folder.mkdir(parents=True)
    return folder


def _our_campaigns(profile: Path, items: list[Item]) -> list[str]:
    """Name our campaigns among the items that nobody had taken out before."""
    named = {name for item in items if (name := campaign_of(item.path))}
    return sorted(named - taken_out(profile / "mods"))


def clear(profile: Path, items: list[Item], bank: Profile | None, now: datetime) -> Path:
    """Move the items out, and empty the bank.

    Args:
        profile: the player's folder.
        items: what to move.
        bank: the content of Player.nfp when its saved values are to go.
        now: names the new folder.

    Returns:
        The folder that holds everything, with its list.

    Raises:
        OSError: a file could not be moved. What moved before can be put back.
    """
    folder = _new_folder(profile, now)
    moved = Moved(
        [item.path.relative_to(profile).as_posix() for item in items],
        _our_campaigns(profile, items),
        list(bank.records) if bank else [],
    )
    moved.save(folder)  # Before the first move, so that a stop in the middle can be undone.
    for item, path in zip(items, moved.paths, strict=True):
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        _ = item.path.rename(folder / path)
    keep_out(profile / "mods", moved.campaigns)
    file = bank_file(profile)
    if bank and file:
        _ = shutil.copy2(file, folder / BEFORE)
        save(file, Profile(bank.head, (), bank.tail))
    return folder
