"""The command `ror-missions`."""

import argparse
import hashlib
import io
import sys
from collections.abc import Sequence
from pathlib import Path

from ror_missions.campaigns import campaign_files, missions_in, one_mission
from ror_missions.cursor import UnreadableError
from ror_missions.facts import facts, summary
from ror_missions.tries import TRIES, TargetExistsError, make


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    campaign: str = ""
    number: int = 0
    folder: Path = Path()


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="ror-missions", description="The missions of AoE1 DE for Return of Rome.")
    commands = parser.add_subparsers(dest="what", required=True)
    read = commands.add_parser("list", help="read every mission of an installed AoE1 DE, and print a line for each")
    show = commands.add_parser("facts", help="print players, objects, map and victory of one mission")
    for each in (read, show):
        _ = each.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Content in it")
    _ = show.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = show.add_argument("number", type=int, help="the number of the mission")
    trial = commands.add_parser("try", help="save the map of one of our tries for Return of Rome")
    _ = trial.add_argument("number", type=int, choices=sorted(TRIES))
    _ = trial.add_argument("folder", type=Path, help="where to save it")
    return parser.parse_args(arguments, _Options())


def _list(installation: Path) -> int:
    """Read all missions. A mission or a file that cannot be read does not stop the others."""
    read, problems = 0, 0
    for path in campaign_files(installation):
        try:
            for mission in missions_in(path):
                try:
                    print(summary(mission))
                    read += 1
                except UnreadableError as problem:
                    problems += 1
                    print(f"{mission.campaign} {mission.number}: {problem}", file=sys.stderr)
        except (UnreadableError, OSError) as problem:
            problems += 1
            print(f"{path.name}: {problem}", file=sys.stderr)
    print(f"{read} missions read to the last byte, {problems} problems")
    return 2 if problems else 0


def _run(options: _Options) -> int:
    if options.what == "list":
        return _list(options.installation)
    if options.what == "try":
        target = make(options.number, options.folder)
        print(f"{target}\nSHA-256: {hashlib.sha256(target.read_bytes()).hexdigest()}")
        return 0
    for line in facts(one_mission(options.installation, options.campaign, options.number)):
        print(line)
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command. The exit code is 0 when all went well, and 2 when a file cannot be read, found or saved."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # A console on Windows does not know every letter of a name.
    try:
        return _run(_options(arguments))
    except (UnreadableError, TargetExistsError, OSError) as problem:
        print(problem, file=sys.stderr)
        return 2
