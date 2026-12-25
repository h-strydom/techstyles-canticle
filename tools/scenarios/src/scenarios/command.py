"""The command `scenarios`."""

import argparse
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from scenarios import differences, limits, offered, technologies
from scenarios.library import UnreadableError, blank
from scenarios.records import BrokenRecordsError, NotesWouldBeLostError, remake
from techtree.tree import UnknownNameError, load
from techtree.tree import UnreadableError as UnreadableTreeError
from techtree.words import not_looked_at

REFUSED = (UnreadableError, technologies.TargetExistsError, BrokenRecordsError, NotesWouldBeLostError)
UNKNOWN = (UnreadableTreeError, UnknownNameError)


class _Options(argparse.Namespace):
    what: str = ""
    first: Path = Path()
    second: Path = Path()
    limit: int = 20
    technology: list[int] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    seconds: int = 30


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="scenarios", description="Scenario files of AoE2 DE.")
    commands = parser.add_subparsers(dest="what", required=True)

    compare = commands.add_parser("compare", help="list every stored field that differs between two files")
    _ = compare.add_argument("first", type=Path)
    _ = compare.add_argument("second", type=Path)
    _ = compare.add_argument("--limit", type=int, default=20, help="the most lines for each section")

    records = commands.add_parser("records", help="measure the library again, and keep the notes in the file")
    _ = records.add_argument("first", type=Path, metavar="file")

    switch = commands.add_parser("switch", help="add triggers that switch technologies off, and on again")
    _ = switch.add_argument("first", type=Path, metavar="base")
    _ = switch.add_argument("second", type=Path, metavar="target")
    _ = switch.add_argument("--technology", type=int, action="append", required=True)
    _ = switch.add_argument("--seconds", type=int, default=30, help="when they are switched on again")

    limited = commands.add_parser("limits", help="check what is switched off in the options, with the technology tree")
    _ = limited.add_argument("first", type=Path, metavar="file")
    _ = limited.add_argument("second", type=Path, metavar="tree", help="a file that `techtree make` wrote")
    return parser.parse_args(arguments, _Options())


def _compare(options: _Options) -> int:
    versions, found = differences.between_files(options.first, options.second)
    if versions[0] != versions[1]:
        print(f"The versions differ: {versions[0]} and {versions[1]}")
    shown: Counter[str] = Counter()
    for each in found:
        section = each.place.partition(".")[0]
        shown[section] += 1
        if shown[section] <= options.limit:
            print(f"{each.place}: {each.first} -> {each.second}")
    for section, count in shown.items():
        if count > options.limit:
            print(f"{section}: {count - options.limit} more")
    print(f"{len(found)} differences")
    return 1 if found else 0


def _records(options: _Options) -> int:
    measured = [*offered.parts_of_triggers(), *offered.settings()]
    document = remake(options.first, offered.LIBRARY, blank().scenario_version, measured)
    for kind, counts in document["known"].items():
        print(f"{kind}: {', '.join(f'{place} {count}' for place, count in counts.items())}")
    return 0


def _limits(options: _Options) -> int:
    refused = False
    for player, problem in limits.of_file(options.first, load(options.second)):
        print(f"Player {player}, {'REFUSED' if problem.refused else 'note'}: {problem.text}")
        refused |= problem.refused
    print(not_looked_at(with_allies=False))
    return 1 if refused else 0


def _run(options: _Options) -> int:
    if options.what == "compare":
        return _compare(options)
    if options.what == "records":
        return _records(options)
    if options.what == "limits":
        return _limits(options)
    technologies.switch_off_and_on(options.first, options.second, options.technology, options.seconds)
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command.

    Returns:
        0 when all went well. 1 when `compare` finds a difference, or `limits` refuses something. 2 when a file cannot
        be read, or something would be lost.
    """
    try:
        return _run(_options(arguments))
    except (*REFUSED, *UNKNOWN) as problem:
        print(problem, file=sys.stderr)  # This output replaces the letters that it does not know.
        return 2
