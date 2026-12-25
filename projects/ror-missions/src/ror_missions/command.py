"""The command `ror-missions`."""

import argparse
import hashlib
import io
import sys
from collections.abc import Sequence
from pathlib import Path

from ror_missions.campaigns import campaign_files, missions_in, one_mission
from ror_missions.cursor import UnreadableError
from ror_missions.documents import DamagedDocumentError, Page, campaign_slug, index, page
from ror_missions.facts import facts, summary
from ror_missions.tree import as_text
from ror_missions.tree_file import read_tree
from ror_missions.tries import TRIES, TargetExistsError, make


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    campaign: str = ""
    number: int = 0
    folder: Path = Path()
    only: str = ""
    check: bool = False


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="ror-missions", description="The missions of AoE1 DE for Return of Rome.")
    commands = parser.add_subparsers(dest="what", required=True)
    read = commands.add_parser("list", help="read every mission of an installed AoE1 DE, and print a line for each")
    show = commands.add_parser("facts", help="print players, objects, map and victory of one mission")
    for each in (read, show):
        _ = each.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Content in it")
    _ = show.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = show.add_argument("number", type=int, help="the number of the mission")
    rules = commands.add_parser("rules", help="write the facts of all missions into their rules documents")
    _ = rules.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Content in it")
    _ = rules.add_argument("folder", type=Path, help="the folder with the documents")
    _ = rules.add_argument(
        "--only", metavar="CAMPAIGN", default="", help="leave the documents of other campaigns alone"
    )
    _ = rules.add_argument("--check", action="store_true", help="write nothing, and fail when a document differs")
    tree = commands.add_parser("tree", help="write the technology tree of the original, which the rules use")
    _ = tree.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Data in it")
    _ = tree.add_argument("folder", type=Path, help="the file to write, original_tree.json")
    _ = tree.add_argument("--check", action="store_true", help="write nothing, and fail when the file differs")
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


def _settle(made: Page, *, check: bool) -> int:
    """Save a page that is not right, or only say so. Give the number of problems."""
    if made.is_right():
        return 0
    if check:
        print(f"{made.path} differs from what the command makes.", file=sys.stderr)
        return 1
    made.path.parent.mkdir(parents=True, exist_ok=True)
    _ = made.path.write_text(made.text, encoding="utf-8", newline="\n")
    print(made.path)
    return 0


def _rules(options: _Options) -> int:
    missions = [mission for path in campaign_files(options.installation) for mission in missions_in(path)]
    chosen = [each for each in missions if options.only in ("", campaign_slug(each.campaign))]
    if not chosen:
        raise UnreadableError(f"No campaign is called {options.only}. Use the name of its folder.")
    problems = sum(_settle(page(mission, options.folder), check=options.check) for mission in chosen)
    problems += _settle(index(missions, options.folder), check=options.check)
    print(f"{len(chosen)} documents, {problems} problems")
    return 2 if problems else 0


def _run(options: _Options) -> int:
    if options.what == "list":
        return _list(options.installation)
    if options.what == "tree":
        return 2 if _settle(Page(options.folder, as_text(read_tree(options.installation))), check=options.check) else 0
    if options.what == "rules":
        return _rules(options)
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
    except (UnreadableError, DamagedDocumentError, TargetExistsError, OSError) as problem:
        print(problem, file=sys.stderr)
        return 2
