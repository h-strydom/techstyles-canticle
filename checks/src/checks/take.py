"""Sets `git take` in the owner's copy, so that it installs what it brings (decision 0020)."""

from pathlib import Path

from checks.commands import git

REMOTE = "agents"  # Only the owner's copy has it.
BEFORE = "!git fetch agents && git merge --ff-only agents/main"
TAKE = f"{BEFORE} && sh after-take.sh"  # What comes after the merge changes in the script, so this stays.


def set_up_take(repository: Path) -> str | None:
    """Set or update the alias, and return what to tell. Nothing in any other copy."""
    if REMOTE not in git(repository, "remote").split():
        return None
    now = git(repository, "config", "--default", "", "--get", "alias.take").strip()
    if now not in {"", BEFORE, TAKE}:
        return f"Your `git take` is not the one we made, so it is left alone. It installs nothing. Ours is: {TAKE}"
    _ = git(repository, "config", "--local", "alias.take", TAKE)
    return "`git take` now installs the campaigns too."
