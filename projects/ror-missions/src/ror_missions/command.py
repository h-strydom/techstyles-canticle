"""The command `ror-missions`."""

import argparse
import io
import sys
from collections.abc import Sequence
from pathlib import Path

from ror_missions.campaigns import campaign_files, missions_in, one_mission
from ror_missions.cursor import UnreadableError
from ror_missions.facts import facts, summary


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    campaign: str = ""
    number: int = 0


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="ror-missions", description="The missions of AoE1 DE for Return of Rome.")
    commands = parser.add_subparsers(dest="what", required=True)
    read = commands.add_parser("list", help="read every mission of an installed AoE1 DE, and print a line for each")
    show = commands.add_parser("facts", help="print players, objects, map and victory of one mission")
    for each in (read, show):
        _ = each.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Content in it")
    _ = show.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = show.add_argument("number", type=int, help="the number of the mission")
    return parser.parse_args(arguments, _Options())


def _list(installation: Path) -> int:
    """Read all missions. One that cannot be read does not stop the others."""
    unreadable = 0
    count = 0
    for path in campaign_files(installation):
        for mission in missions_in(path):
            count += 1
            try:
                print(summary(mission))
            except UnreadableError as problem:
                unreadable += 1
                print(f"{mission.campaign} {mission.number}: {problem}", file=sys.stderr)
    print(f"{count - unreadable} of {count} missions read to the last byte")
    return 2 if unreadable else 0


def _run(options: _Options) -> int:
    if options.what == "list":
        return _list(options.installation)
    for line in facts(one_mission(options.installation, options.campaign, options.number)):
        print(line)
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command. The exit code is 0 when all went well, and 2 when a file cannot be read or found."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # A console on Windows does not know every letter of a name.
    try:
        return _run(_options(arguments))
    except UnreadableError as problem:
        print(problem, file=sys.stderr)
        return 2
