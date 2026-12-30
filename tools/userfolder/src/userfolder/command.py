"""The command `userfolder`: clears the player's folder, or puts back what it took out."""

import argparse
import io
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from userfolder.bank import BankError
from userfolder.bankfile import bank_file, checked, load
from userfolder.campaigns import sort
from userfolder.clearing import ChangedError, Values, clear
from userfolder.items import Item, find
from userfolder.kinds import Kind
from userfolder.profile import NoProfileError, find_profile, games_folder
from userfolder.putting_back import named, put_back, waiting
from userfolder.record import load as load_list
from userfolder.running import game_runs
from userfolder.words import left_alone, listing

RUNNING = "The game is running. Close Age of Empires II DE, then try again. Nothing was changed."
UNKNOWN = "Windows did not say whether the game runs. Make sure that it is closed."
CLEAR = r".\tools\userfolder\clear.cmd"  # As it is typed in the top folder, in cmd and in PowerShell.
STAYS_OUT = "`git take` does not bring back a campaign of ours that you cleared."
BRING_BACK = r"projects\ror-missions\install.cmd does, a published one only with --only NAME. Better subscribe to it."


class _Options(argparse.Namespace):
    kinds: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    dry_run: bool = False
    put_back: str | None = None
    official: bool = False
    unknown: bool = False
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
    _ = parser.add_argument(
        "--official", action="store_true", help="banks: also the saved choices of the game's own campaigns"
    )
    _ = parser.add_argument(
        "--unknown", action="store_true", help="banks: also the values of campaigns that are not found"
    )
    _ = parser.add_argument(
        "--put-back",
        nargs="?",
        const="",
        metavar="FOLDER",
        help="put back what the last run took out, or the run of this dated folder",
    )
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


def _bank(options: _Options, profile: Path) -> tuple[Values | None, list[str]]:
    """Return the saved values to take, and the lines about those that stay."""
    file = bank_file(profile)
    if Kind.BANKS not in _kinds(options.kinds) or file is None:
        return None, []
    try:
        bank = load(file)
    except BankError as problem:
        return None, [f"Campaign banks: {file} is left alone. {problem}"]
    found = sort(profile, bank.records)
    taken = found.custom + (found.official if options.official else ()) + (found.unknown if options.unknown else ())
    stay = left_alone(() if options.official else found.official, () if options.unknown else found.unknown)
    values = Values(bank, taken)
    if taken:
        try:
            _ = checked(values.kept())
        except BankError as problem:
            return None, [f"Campaign banks: {file} is left alone. {problem}"]
    return (values if taken else None), list(stay)


def _command(options: _Options, profile: Path, choice: str, words: str) -> str:
    """Return the command as it is typed, for the same folder as this run."""
    which = f' --profile "{profile.absolute()}"' if options.profile or choice else ""
    return f"    {CLEAR} {words}{which}"


def _clear(options: _Options) -> int:
    profile, choice = find_profile(games_folder(), options.profile)
    print(f"Your folder: {profile}")
    if choice:
        print(choice)
    if _in_the_way(dry_run=options.dry_run):
        print(RUNNING)
        return 2
    found = find(profile, _kinds(options.kinds))
    values, stay = _bank(options, profile)
    for line in [*listing(profile, found, values.taken if values else ()), *stay]:
        print(line)
    if not found.items and not values:
        print("There is nothing to clear.")
        return 0
    if options.dry_run or not _yes("Move all that is listed out of the game? Type yes and press Enter: "):
        print("Nothing was changed.")
        return 0
    return _move(options, profile, choice, found.items, values)


def _move(options: _Options, profile: Path, choice: str, items: list[Item], values: Values | None) -> int:
    """Move what was listed, after the yes."""
    if _in_the_way(dry_run=False):  # It may have been started while the question waited.
        print(RUNNING)
        return 2
    back = _command(options, profile, choice, "--put-back")
    try:
        folder = clear(profile, items, values, datetime.now().astimezone())
    except ChangedError as problem:
        print(problem)
        return 2
    except OSError as problem:
        print(f"Stopped: {problem}\nClose every program that shows this folder. To put back what moved:\n{back}")
        return 2
    print(f"Moved to {folder}. Nothing was deleted.\nTo put it all back:\n{back}")
    if load_list(folder).campaigns:
        print(STAYS_OUT)
        print(BRING_BACK)
    return 0


def _put_back(options: _Options) -> int:
    profile, choice = find_profile(games_folder(), options.profile)
    if _in_the_way(dry_run=options.dry_run):
        print(RUNNING)
        return 2
    folders = waiting(profile)
    wanted = options.put_back or ""
    folder = named(profile, wanted) if wanted else next(reversed(folders), None)
    if folder is None:
        print(f"There is no cleared folder {wanted}." if wanted else "There is nothing to put back.")
        return 2 if wanted else 0
    if options.dry_run:
        print(f"Would put back what is in {folder}\nNothing was changed.")
        return 0
    done = put_back(profile, folder)
    print(f"Put back from {folder.name}: {done.paths} files and folders, {done.values} saved values.")
    if done.not_back:
        print(f"Not put back, and still in {folder}:")
        print("\n".join(f"  {each}" for each in done.not_back))
        print("To try these again:")
        print(_command(options, profile, choice, f"--put-back {folder.name}"))
    if older := len([each for each in folders if each != folder]):
        print(f"Other runs that are still cleared: {older}. For the one before:")
        print(_command(options, profile, choice, "--put-back"))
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
        return _put_back(options) if options.put_back is not None else _clear(options)
    except (NoProfileError, BankError, OSError) as problem:
        print(problem)
        return 2
