"""Moves what was found into a new dated folder. Nothing is deleted."""

import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from userfolder.bank import Profile, Record
from userfolder.bankfile import bank_file, checked, load, save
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


@dataclass(frozen=True)
class Values:
    """The saved values to take out, and the content of Player.nfp that holds them."""

    bank: Profile  # As it was when the list was shown.
    taken: tuple[Record, ...]

    def kept(self) -> Profile:
        """Return the content without them."""
        left = tuple(record for record in self.bank.records if record not in self.taken)
        return Profile(self.bank.head, left, self.bank.tail)


class ChangedError(Exception):
    """Player.nfp is not what was listed. Writing our content would bring back older progress."""


def clear(profile: Path, items: list[Item], values: Values | None, now: datetime) -> Path:
    """Move the items out, and take the values out of the bank.

    Args:
        profile: the player's folder.
        items: what to move.
        values: the saved values that are to go, when there are any.
        now: names the new folder.

    Returns:
        The folder that holds everything, with its list.

    Raises:
        ChangedError: Player.nfp was written since it was listed. Nothing was changed.
        OSError: a file could not be moved. What moved before can be put back.
    """
    file = bank_file(profile)
    if values:
        if file is None or load(file) != values.bank:
            raise ChangedError("Player.nfp changed while the question waited, so nothing was changed. Run it again.")
        _ = checked(values.kept())
    folder = _new_folder(profile, now)
    moved = Moved(
        [item.path.relative_to(profile).as_posix() for item in items],
        _our_campaigns(profile, items),
        list(values.taken) if values else [],
    )
    # Both before the first change, so that a stop in the middle can be undone, and `git take` installs nothing again.
    moved.save(folder)
    keep_out(profile / "mods", moved.campaigns)
    if values and file:  # Right after it was read, before the slower moves.
        _ = shutil.copy2(file, folder / BEFORE)
        save(file, values.kept())
    for item, path in zip(items, moved.paths, strict=True):
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        _ = item.path.rename(folder / path)
    return folder
