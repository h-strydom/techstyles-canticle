"""The command `ror-missions install`, for somebody who only wants to play.

All mods are built before the first one is changed, so a build that fails leaves the game as it was. A mod that is
still what a build would give is left as it is.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from ror_missions.build import build as build_mod
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.game_folder import find_game
from ror_missions.inputs import inputs_of
from ror_missions.installed import InstallError, Old, inspect, is_current, names_of, write_marker
from ror_missions.kept import KEPT, all_missions, one_campaign
from ror_missions.live import live_campaigns, reminders
from ror_missions.mod import check
from ror_missions.news import version
from ror_missions.screens import screen_of
from ror_missions.swap import exchange, recover, work_folder
from ror_missions.switched import is_on
from userfolder.profile import NoProfileError, find_profile, games_folder
from userfolder.removed import keep_out, let_in, taken_out
from userfolder.running import game_runs

__all__ = ["InstallError", "Wishes", "install", "published_reminders"]

RUNNING = "The game is running. Close Age of Empires II DE, then try again. Nothing was changed."


@dataclass(frozen=True)
class Wishes:
    """What the player asked for on the command line."""

    game: Path | None
    profile: str
    only: tuple[str, ...]  # Empty for the finished ones.
    remove: bool
    dry_run: bool
    after_take: bool = False  # `git take` runs it, so it says less.


@dataclass(frozen=True)
class Wanted:
    """A campaign that has to be built."""

    missions: tuple[Mission, ...]
    inputs: str

    @property
    def title(self) -> str:
        return self.missions[0].campaign


def build(missions: tuple[Mission, ...], game: Path, work: Path) -> Path:
    """Build a mod, with a dot for each mission so that nobody thinks that it hangs."""

    def say(_: str) -> None:
        print(".", end="", flush=True)

    print(f"Building {missions[0].campaign}, which can take a few minutes ", end="", flush=True)
    try:
        return build_mod(missions, game, work / "mod", say)
    finally:
        print()


def _chosen(only: tuple[str, ...], *, unfinished: bool = False) -> list[tuple[Mission, ...]]:
    missions = all_missions(KEPT)
    if only:
        return [one_campaign(missions, each) for each in only]
    names = dict.fromkeys(mission.campaign for mission in missions)
    wanted = [name for name in names if unfinished or screen_of(campaign_slug(name)).get("finished", False)]
    return [one_campaign(missions, name) for name in wanted]


def _game_is_running(*, dry_run: bool) -> bool:
    """Say whether the game is in the way of a change."""
    runs = game_runs()
    if runs and dry_run:
        print("The game is running. Close it before you run this without --dry-run.")
    if runs is None:
        print("Windows did not say whether the game runs. Make sure that it is closed.")
    return bool(runs) and not dry_run


def _ours_to_remove(only: tuple[str, ...], local: Path) -> list[Old]:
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
    _take_out(wishes, mods)
    if not wishes.dry_run:
        keep_out(mods, (campaign_slug(each[0].campaign) for each in _chosen(wishes.only, unfinished=True)))


def _take_out(wishes: Wishes, mods: Path) -> None:
    found = _ours_to_remove(wishes.only, mods / "local")
    if not found:
        print("There is nothing of ours to take out.")
        return
    if wishes.dry_run:
        for old in found:
            print(f"Would {'move out of the game and keep' if old.changed else 'take out'}: {old.folder}")
        return
    notes: list[str] = []
    try:
        exchange(mods, found, None, notes.append)
        for old in found:
            print(f"Removed: {old.folder.name}")
    finally:
        for note in notes:
            print(note)


def _switch_on(mods: Path, titles: list[str]) -> None:
    off = [title for title in titles if not is_on(mods, title)]
    if not off:
        print("All are switched on. Start the game.")
        return
    names = ", ".join(f"'{title}'" for title in off)
    print(f"Still to switch on, once: {names}. Start the game, click Mods, switch on, then start the game again.")
    print("You find them under Single Player, Campaigns, Custom Campaigns.")


def _would_install(wanted: Wanted, local: Path) -> None:
    ours = inspect(local / wanted.title, None)
    what = "replace our" if ours else "add the"
    count = len(wanted.missions)
    print(f"Would build {wanted.title} ({count} missions) and {what} mod {local / wanted.title}")
    if not ours and os.path.lexists(local / wanted.title):
        print("That folder has no mark of ours. It is replaced only if it holds nothing but files of our mod.")


def _olds(title: str, local: Path, built: Path) -> list[Old]:
    """Return the mods of ours that the built one replaces, or stop when one of them has to stay."""
    target = local / built.name
    looked = (inspect(local / name, built if local / name == target else None) for name in names_of(title))
    return [old for old in looked if old]


def _put_in(wanted: list[Wanted], game: Path, mods: Path) -> None:
    local = mods / "local"
    local.mkdir(parents=True, exist_ok=True)
    with work_folder(mods) as work:
        try:
            built = [build(each.missions, game, work / str(number)) for number, each in enumerate(wanted)]
        except (UnreadableError, OSError) as problem:
            raise InstallError(f"The mod could not be built, so nothing was changed: {problem}") from problem
        # All of them before the first change. What a folder without a mark may hold is known only now.
        replaced = [_olds(each.title, local, folder) for each, folder in zip(wanted, built, strict=True)]
        if _game_is_running(dry_run=False):  # The build takes so long that the game may have been started.
            raise InstallError(RUNNING)
        for each, folder, olds in zip(wanted, built, replaced, strict=True):
            write_marker(folder, campaign_slug(each.title), each.inputs, version())
            exchange(mods, olds, (folder, local / folder.name), print)
            print(f"{each.title}: {'updated' if olds else 'installed, new'}")


def _current(title: str, local: Path, inputs: str) -> bool:
    """Say whether nothing is to do. A mod of ours under a former name has to be taken out."""
    former = any(inspect(local / name, None) for name in names_of(title)[1:])
    return is_current(local / title, inputs) and not former


def _unfinished_that_are_in(local: Path) -> list[tuple[Mission, ...]]:
    return [
        missions
        for missions in _chosen((), unfinished=True)
        if not screen_of(campaign_slug(missions[0].campaign)).get("finished", False)
        and any(inspect(local / name, None) for name in names_of(missions[0].campaign))
    ]


def _wished(wishes: Wishes, mods: Path) -> list[tuple[Mission, ...]]:
    """Return the campaigns to install.

    A published one is installed only when it is named. After a take, an unfinished one that is in the game is updated
    too, and what somebody took out stays out.
    """
    campaigns = _chosen(wishes.only)
    if wishes.after_take and not wishes.only:
        campaigns += _unfinished_that_are_in(mods / "local")
    if not wishes.only:
        published = {live.campaign for live in live_campaigns()}
        campaigns = [each for each in campaigns if campaign_slug(each[0].campaign) not in published]
    if not wishes.after_take:
        return campaigns
    out = taken_out(mods)
    staying = [each[0].campaign for each in campaigns if campaign_slug(each[0].campaign) in out]
    if staying:
        print(f"{', '.join(staying)}: taken out by you, `uv run canticle install --all` brings it back.")
    return [each for each in campaigns if each[0].campaign not in staying]


def _look_first(titles: list[str], game: Path, local: Path) -> None:
    for title in titles:
        check(title, game)
        for name in names_of(title):
            _ = inspect(local / name, None)  # What has to stay stops the run before the long build.


def _install(wishes: Wishes, mods: Path, *, running: bool) -> None:
    campaigns = _wished(wishes, mods)
    if not campaigns:
        return
    titles = [missions[0].campaign for missions in campaigns]
    local = mods / "local"
    game = find_game(wishes.game)
    if not wishes.after_take:
        print(f"The game: {game}")
    _look_first(titles, game, local)
    wanted: list[Wanted] = []
    for missions, inputs in zip(campaigns, inputs_of(titles, game), strict=True):
        if _current(missions[0].campaign, local, inputs):
            print(f"{missions[0].campaign}: already up to date")
        else:
            wanted.append(Wanted(missions, inputs))
    if wishes.dry_run:
        for each in wanted:
            _would_install(each, local)
        return
    if wanted:
        if running:
            raise InstallError(RUNNING)
        _put_in(wanted, game, mods)
    if not wishes.after_take:  # By hand, so whatever was taken out is wanted again.
        let_in(mods, map(campaign_slug, titles) if wishes.only else None)
    _switch_on(mods, titles)


def install(wishes: Wishes) -> int:
    """Install our mods, or take them out. Returns the exit code."""
    profile, choice = find_profile(games_folder(), wishes.profile)
    if not wishes.after_take:
        print(f"Your folder: {profile}")
    if choice:
        print(choice)
    running = _game_is_running(dry_run=wishes.dry_run)
    if not running:
        recover(profile / "mods", print, dry_run=wishes.dry_run)
    if not wishes.remove:
        _install(wishes, profile / "mods", running=running)
    elif running:
        raise InstallError(RUNNING)
    else:
        _remove(wishes, profile / "mods")
    if wishes.dry_run:
        print("Nothing was changed.")
    return 0


def published_reminders(wishes: Wishes) -> list[str]:
    """Return what to say last, after all else, about campaigns that are published."""
    if wishes.remove:
        return []
    try:
        profile, _ = find_profile(games_folder(), wishes.profile)
        return reminders(profile / "mods", live_campaigns(), named=bool(wishes.only))
    except (NoProfileError, OSError):  # The install has said why already.
        return []
