"""The command `userfolder`: clears the player's folder, or puts back what it took out."""

import argparse
import io
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from userfolder.bank import BankError, Profile
from userfolder.bankfile import bank_file, load
from userfolder.clearing import clear
from userfolder.items import find
from userfolder.kinds import Kind
from userfolder.profile import NoProfileError, find_profile, games_folder
from userfolder.putting_back import put_back, waiting
from userfolder.record import load as load_list
from userfolder.running import game_runs
from userfolder.words import listing

RUNNING = "The game is running. Close Age of Empires II DE, then try again. Nothing was changed."
UNKNOWN = "Windows did not say whether the game runs. Make sure that it is closed."
BACK = "clear.cmd --put-back"


class _Options(argparse.Namespace):
    kinds: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    dry_run: bool = False
    put_back: bool = False
    profile: str = ""


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(
        prog="userfolder",
        description="Moves scenarios, campaigns, data mods and campaign banks out of the game. It deletes nothing.",
    )
    _ = parser.add_argument(
        "kinds", nargs="*", metavar="KIND", help=f"{', '.join(Kind)} or all. With no word, it is all of them"
    )
    _ = parser.add_argument("--dry-run", action="store_true", help="change nothing, and say what would happen")
    _ = parser.add_argument("--put-back", action="store_true", help="put back what the last run took out")
    _ = parser.add_argument(
        "--profile", metavar="FOLDER", default="", help="your folder in Games/Age of Empires 2 DE, or its number"
    )
    options = parser.parse_args(arguments, _Options())
    if unknown := [word for word in options.kinds if word not in {*Kind, "all"}]:
        parser.error(f"unknown kind: {', '.join(unknown)}. Choose from {', '.join(Kind)} and all.")
    return options


def _kinds(words: list[str]) -> frozenset[Kind]:
    return frozenset(Kind) if not words or "all" in words else frozenset(map(Kind, words))


def _in_the_way(*, dry_run: bool) -> bool:
    runs = game_runs()
    if runs is None:
        print(UNKNOWN)
    if runs and dry_run:
        print("The game is running. Close it before you run this without --dry-run.")
    return bool(runs) and not dry_run


def _yes(question: str) -> bool:
    try:
        return input(question).strip().casefold() in {"y", "yes"}
    except EOFError:
        return False


def _bank(options: _Options, profile: Path) -> Profile | None:
    """Return the content of Player.nfp when there are values to clear."""
    file = bank_file(profile)
    if Kind.BANKS not in _kinds(options.kinds) or file is None:
        return None
    try:
        found = load(file)
    except BankError as problem:
        print(f"Campaign banks: {file} is left alone. {problem}")
        return None
    return found if found.records else None


def _clear(options: _Options) -> int:
    profile, choice = find_profile(games_folder(), options.profile)
    print(f"Your folder: {profile}")
    if choice:
        print(choice)
    if _in_the_way(dry_run=options.dry_run):
        print(RUNNING)
        return 2
    found = find(profile, _kinds(options.kinds))
    bank = _bank(options, profile)
    records = list(bank.records) if bank else []
    for line in listing(profile, found, records):
        print(line)
    if not found.items and not records:
        print("There is nothing to clear.")
        return 0
    if options.dry_run or not _yes("Move all that is listed out of the game? Type yes and press Enter: "):
        print("Nothing was changed.")
        return 0
    if _in_the_way(dry_run=False):  # It may have been started while the question waited.
        print(RUNNING)
        return 2
    try:
        folder = clear(profile, found.items, bank, datetime.now().astimezone())
    except OSError as problem:
        print(f"Stopped: {problem}\nClose every program that shows this folder. To put back what moved: {BACK}")
        return 2
    print(f"Moved to {folder}. Nothing was deleted.\nTo put it all back: {BACK}")
    if load_list(folder).campaigns:
        print("`git take` does not bring back a campaign of ours that you cleared. install.cmd does.")
    return 0


def _put_back(options: _Options) -> int:
    profile, _ = find_profile(games_folder(), options.profile)
    if _in_the_way(dry_run=options.dry_run):
        print(RUNNING)
        return 2
    folders = waiting(profile)
    if not folders:
        print("There is nothing to put back.")
        return 0
    if options.dry_run:
        print(f"Would put back what is in {folders[-1]}\nNothing was changed.")
        return 0
    done = put_back(profile, folders[-1])
    print(f"Put back from {done.folder.name}: {done.paths} files and folders, {done.values} saved values.")
    for name in done.in_the_way:
        print(f"Not put back, because something else is there now: {name}. Ours stays in {done.folder}")
    if older := len(folders) - 1:
        print(f"Older runs that are still cleared: {older}. Run it again for the one before.")
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command.

    Args:
        arguments: the words of the command line, or nothing for those of this process.

    Returns:
        0 when all went well, and 2 when something could not be done.
    """
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # A console on Windows does not know every letter of a name.
    options = _options(arguments)
    try:
        return _put_back(options) if options.put_back else _clear(options)
    except (NoProfileError, BankError, OSError) as problem:
        print(problem)
        return 2
