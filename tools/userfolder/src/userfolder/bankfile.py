"""Reads and writes Player.nfp on the disk. A new content is read back before it takes the place of the old one."""

from pathlib import Path

from userfolder.bank import BankError, Profile, read
from userfolder.links import below, is_link

NAME = "Player.nfp"


def bank_file(folder: Path) -> Path | None:
    """Return the file of the player's folder, or nothing when there is none or it is a link."""
    profile = below(folder, "profile")
    if profile is None or is_link(profile / NAME) or not (profile / NAME).is_file():
        return None
    return profile / NAME


def load(file: Path) -> Profile:
    """Read the file.

    Raises:
        BankError: it has another form.
    """
    return read(file.read_bytes())


def checked(profile: Profile) -> bytes:
    """Return the content to write.

    Raises:
        BankError: it would not read back as the same, so it must not be written.
    """
    data = profile.packed()
    if read(data) != profile:
        raise BankError("The new content does not read back.")
    return data


def save(file: Path, profile: Profile) -> None:
    """Write the file in one step, so a stop leaves the old or the new one.

    Raises:
        BankError: as `checked`, and nothing was written.
    """
    data = checked(profile)
    new = file.with_name(f"{NAME}.canticle-new")
    try:
        _ = new.write_bytes(data)
        _ = new.replace(file)
    finally:
        new.unlink(missing_ok=True)
