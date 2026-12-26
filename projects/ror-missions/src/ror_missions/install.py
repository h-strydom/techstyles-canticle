"""The command `ror-missions install`, for somebody who only wants to play.

All mods are built before the first one is changed, so a build that fails leaves the game as it was.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from ror_missions.build import build as build_mod
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.game_folder import find_game
from ror_missions.installed import InstallError, Old, inspect, names_of, write_marker
from ror_missions.kept import KEPT, all_missions, one_campaign
from ror_missions.mod import check, screen_of
from ror_missions.profile_folder import find_profile, games_folder
from ror_missions.running import game_runs
from ror_missions.swap import exchange, recover, work_folder
from ror_missions.switched import is_on

__all__ = ["InstallError", "Wishes", "install"]


@dataclass(frozen=True)
class Wishes:
    """What the player asked for on the command line."""

    game: Path | None
    profile: str
    only: str
    remove: bool
    dry_run: bool


def build(missions: tuple[Mission, ...], game: Path, work: Path) -> Path:
    """Build a mod, and say in plain words how far it is."""
    left = iter(missions)

    def say(_: str) -> None:
        print(f"  mission {next(left).number} of {len(missions)} is ready", flush=True)

    print(f"Building {missions[0].campaign}. This can take a few minutes.", flush=True)
    return build_mod(missions, game, work / "mod", say)


def _chosen(only: str, *, unfinished: bool = False) -> list[tuple[Mission, ...]]:
    missions = all_missions(KEPT)
    if only:
        return [one_campaign(missions, only)]
    names = dict.fromkeys(mission.campaign for mission in missions)
    wanted = [name for name in names if unfinished or screen_of(campaign_slug(name)).get("finished", False)]
    return [one_campaign(missions, name) for name in wanted]


def _refuse_running(*, dry_run: bool) -> None:
    runs = game_runs()
    if runs and not dry_run:
        raise InstallError("The game is running. Close Age of Empires II DE, then try again. Nothing was changed.")
    if runs:
        print("The game is running. Close it before you run this without --dry-run.")
    if runs is None:
        print("Windows did not say whether the game runs. Make sure that it is closed.")


def _ours_to_remove(only: str, local: Path) -> list[Old]:
    found: list[Old] = []
    for missions in _chosen(only, unfinished=True):
        for name in names_of(missions[0].campaign):
            old = inspect(local / name, None)
            if old:
                found.append(old)
            elif os.path.lexists(local / name):
                print(f"Left alone, because it has no mark of ours: {local / name}")
    return found


def _remove(wishes: Wishes, mods: Path) -> None:
    found = _ours_to_remove(wishes.only, mods / "local")
    if not found:
        print("There is nothing of ours to take out.")
        return
    if wishes.dry_run:
        for old in found:
            print(f"Would {'move out of the game and keep' if old.changed else 'take out'}: {old.folder}")
        return
    exchange(mods, found, None, print)
    for old in found:
        print(f"Taken out: {old.folder.name}")


def _next_step(mods: Path, title: str) -> str:
    if is_on(mods, title):
        how = f"'{title}' is switched on already. Start the game."
    else:
        how = (
            f"To switch on '{title}', once: start the game, click Mods, and switch it on. "
            "Then close the game and start it again."
        )
    return f"{how}\nYou find it under Single Player, Campaigns, Custom Campaigns."


def _would_install(missions: tuple[Mission, ...], local: Path) -> None:
    title = missions[0].campaign
    ours = inspect(local / title, None)
    what = "replace our" if ours else "add the"
    print(f"Would build {title} ({len(missions)} missions) and {what} mod {local / title}")
    if not ours and os.path.lexists(local / title):
        print("That folder has no mark of ours. It is replaced only if it holds nothing but files of our mod.")


def _olds(title: str, local: Path, built: Path) -> list[Old]:
    """Return the mods of ours that the built one replaces, or stop when one of them has to stay."""
    target = local / built.name
    looked = (inspect(local / name, built if local / name == target else None) for name in names_of(title))
    return [old for old in looked if old]


def _put_in(campaigns: list[tuple[Mission, ...]], game: Path, mods: Path) -> None:
    local = mods / "local"
    local.mkdir(parents=True, exist_ok=True)
    with work_folder(mods) as work:
        try:
            built = [build(missions, game, work / str(number)) for number, missions in enumerate(campaigns)]
        except (UnreadableError, OSError) as problem:
            raise InstallError(f"The mod could not be built, so nothing was changed: {problem}") from problem
        titles = [missions[0].campaign for missions in campaigns]
        # All of them before the first change. What a folder without a mark may hold is known only now.
        replaced = [_olds(title, local, folder) for title, folder in zip(titles, built, strict=True)]
        _refuse_running(dry_run=False)  # The build takes so long that the game may have been started.
        for title, folder, olds in zip(titles, built, replaced, strict=True):
            write_marker(folder, campaign_slug(title))
            exchange(mods, olds, (folder, local / folder.name), print)
            print(f"Installed: {local / folder.name}")


def _install(wishes: Wishes, mods: Path) -> None:
    campaigns = _chosen(wishes.only)
    local = mods / "local"
    game = find_game(wishes.game)
    print(f"The game: {game}")
    for missions in campaigns:
        check(missions[0].campaign, game)
        for name in names_of(missions[0].campaign):
            _ = inspect(local / name, None)  # What has to stay stops the run before the long build.
    if wishes.dry_run:
        for missions in campaigns:
            _would_install(missions, local)
        return
    _put_in(campaigns, game, mods)
    for missions in campaigns:
        print(_next_step(mods, missions[0].campaign))


def install(wishes: Wishes) -> int:
    """Install our mods, or take them out. Returns the exit code."""
    profile, choice = find_profile(games_folder(), wishes.profile)
    print(f"Your folder: {profile}")
    if choice:
        print(choice)
    _refuse_running(dry_run=wishes.dry_run)
    recover(profile / "mods", print, dry_run=wishes.dry_run)
    if wishes.remove:
        _remove(wishes, profile / "mods")
    else:
        _install(wishes, profile / "mods")
    if wishes.dry_run:
        print("Nothing was changed.")
    return 0
