"""The command `ror-missions install`, for somebody who only wants to play.

All mods are built before the first one is changed, so a build that fails leaves the game as it was.
"""

import tempfile
from dataclasses import dataclass
from pathlib import Path

from ror_missions.build import build as build_mod
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.game_folder import find_game
from ror_missions.installed import InstallError, move, ours, put, refuse_foreign
from ror_missions.kept import KEPT, all_missions, one_campaign
from ror_missions.mod import check, screen_of
from ror_missions.profile_folder import find_profile, games_folder
from ror_missions.running import game_runs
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


def _chosen(only: str) -> list[tuple[Mission, ...]]:
    missions = all_missions(KEPT)
    if only:
        return [one_campaign(missions, only)]
    names = dict.fromkeys(mission.campaign for mission in missions)
    finished = [name for name in names if screen_of(campaign_slug(name)).get("finished", False)]
    return [one_campaign(missions, name) for name in finished]


def _refuse_running(*, dry_run: bool) -> None:
    runs = game_runs()
    if runs and not dry_run:
        raise InstallError("The game is running. Close Age of Empires II DE, then try again. Nothing was changed.")
    if runs:
        print("The game is running. Close it before you run this without --dry-run.")
    if runs is None:
        print("Windows did not say whether the game runs. Make sure that it is closed.")


def _remove(wishes: Wishes, mods: Path) -> None:
    slug = campaign_slug(_chosen(wishes.only)[0][0].campaign) if wishes.only else ""
    found = [mod for mod, campaign in ours(mods / "local").items() if slug in ("", campaign)]
    if not found:
        print("There is nothing of ours to take out.")
        return
    if wishes.dry_run:
        for mod in found:
            print(f"Would take out: {mod}")
        return
    with tempfile.TemporaryDirectory(dir=mods, prefix="canticle-", ignore_cleanup_errors=True) as aside:
        for number, mod in enumerate(found):
            move(mod, Path(aside) / str(number))
            print(f"Taken out: {mod.name}")


def _next_step(mods: Path, title: str) -> str:
    if is_on(mods, title):
        how = f"'{title}' is switched on already. Start the game."
    else:
        how = (
            f"To switch on '{title}', once: start the game, click Mods, and switch it on. "
            "Then close the game and start it again."
        )
    return f"{how}\nYou find it under Single Player, Campaigns, Custom Campaigns."


def _install(wishes: Wishes, mods: Path) -> None:
    campaigns = _chosen(wishes.only)
    local = mods / "local"
    game = find_game(wishes.game)
    print(f"The game: {game}")
    for missions in campaigns:
        check(missions[0].campaign, game)
    if wishes.dry_run:
        for missions in campaigns:
            title = missions[0].campaign
            what = "replace our" if local / title in ours(local) else "add the"
            print(f"Would build {title} ({len(missions)} missions) and {what} mod {local / title}")
            if (local / title).exists() and local / title not in ours(local):
                print("That folder has no mark of ours. It is replaced only if it holds nothing but files of our mod.")
        return
    local.mkdir(parents=True, exist_ok=True)
    # On the same drive as the mods, so that a finished mod moves into place in one step.
    with tempfile.TemporaryDirectory(dir=mods, prefix="canticle-", ignore_cleanup_errors=True) as work:
        try:
            built = [
                (campaign_slug(missions[0].campaign), build(missions, game, Path(work) / str(number)))
                for number, missions in enumerate(campaigns)
            ]
        except (UnreadableError, OSError) as problem:
            raise InstallError(f"The mod could not be built, so nothing was changed: {problem}") from problem
        for _, folder in built:  # All of them before the first change. What a mod holds is known only now.
            refuse_foreign(local, folder)
        _refuse_running(dry_run=False)  # The build takes so long that the game may have been started.
        for slug, folder in built:
            put(folder, slug, local, Path(work))
            print(f"Installed: {local / folder.name}")
    for missions in campaigns:
        print(_next_step(mods, missions[0].campaign))


def install(wishes: Wishes) -> int:
    """Install our mods, or take them out. Returns the exit code."""
    profile, choice = find_profile(games_folder(), wishes.profile)
    print(f"Your folder: {profile}")
    if choice:
        print(choice)
    _refuse_running(dry_run=wishes.dry_run)
    if wishes.remove:
        _remove(wishes, profile / "mods")
    else:
        _install(wishes, profile / "mods")
    if wishes.dry_run:
        print("Nothing was changed.")
    return 0
