"""The command `ror-missions`."""

import argparse
import hashlib
import io
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from ror_missions.campaigns import Mission, campaign_files, missions_in, one_mission
from ror_missions.comfort import Comfort, chosen
from ror_missions.compare import compare
from ror_missions.cursor import UnreadableError
from ror_missions.facts import facts, summary
from ror_missions.layout import ENDING, convert, short_name
from ror_missions.originals import read
from ror_missions.tries import TRIES, TargetExistsError, make
from ror_missions.written import read_written


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    campaign: str = ""
    number: int = 0
    original: bool = False
    folder: Path = Path()


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="ror-missions", description="The missions of AoE1 DE for Return of Rome.")
    commands = parser.add_subparsers(dest="what", required=True)
    listing = commands.add_parser("list", help="read every mission of an installed AoE1 DE, and print a line for each")
    show = commands.add_parser("facts", help="print players, objects, map and victory of one mission")
    build = commands.add_parser("convert", help="save every mission as a scenario of Return of Rome, and compare each")
    look = commands.add_parser("compare", help="compare scenarios of Return of Rome with their originals")
    for each in (build, look):
        _ = each.add_argument("--campaign", default="", help="only campaigns with this in their name")
    for each in (listing, show, build, look):
        _ = each.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Content in it")
    _ = show.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = show.add_argument("number", type=int, help="the number of the mission")
    for each in (build, look):
        _ = each.add_argument("--original", action="store_true", help="without our comfort (comfort.md)")
        _ = each.add_argument("folder", type=Path, help="where the scenarios are, outside every repository")
    trial = commands.add_parser("try", help="save the map of one of our tries for Return of Rome")
    _ = trial.add_argument("number", type=int, choices=sorted(TRIES))
    _ = trial.add_argument("folder", type=Path, help="where to save it")
    return parser.parse_args(arguments, _Options())


def _each(installation: Path, campaign: str, work: Callable[[Mission], str]) -> int:
    """Do the work for all missions, and print what it says. One that goes wrong does not stop the others."""
    done, problems = 0, 0
    for path in campaign_files(installation):
        if campaign.casefold() not in path.stem.casefold():
            continue
        try:
            for mission in missions_in(path):
                try:
                    print(work(mission))
                    done += 1
                except (UnreadableError, OSError) as problem:
                    problems += 1
                    print(f"{mission.campaign} {mission.number}: {problem}", file=sys.stderr)
        except (UnreadableError, OSError) as problem:
            problems += 1
            print(f"{path.name}: {problem}", file=sys.stderr)
    print(f"{done} missions without a problem, {problems} problems")
    return 2 if problems or not done else 0


def _compared(mission: Mission, folder: Path, comfort: Comfort) -> str:
    """Compare one mission, and keep the list of its differences beside the scenario."""
    name = short_name(mission)
    path = folder / f"{name}{ENDING}"
    original = read(mission.content)
    wanted = comfort.on_top_of(original, name)
    found = compare(wanted, read_written(path))
    lines = [f"exception: {count} x {change}" for change, count in sorted(found.left_out.items())]
    lines += [f"substitute: {count} x {change}" for change, count in sorted(found.substitutes.items())]
    lines += [f"note: {note}" for note in found.notes]
    lines += [
        f"comfort: player {new.number} has a population limit of {new.population}, and not {old.population}"
        for old, new in zip(original.players, wanted.players, strict=True)
        if old.population != new.population
    ]
    _ = path.with_suffix(".differences.txt").write_text("\n".join([*lines, *found.wrong, ""]), encoding="utf-8")
    if found.wrong:
        raise UnreadableError(f"{len(found.wrong)} things are wrong. The first: {found.wrong[0]}")
    objects = f"{found.kept} objects kept, {found.left_out.total()} exceptions"
    return f"{mission.campaign} {mission.number}: {found.tiles} tiles, {objects}"


def _converted(mission: Mission, folder: Path, comfort: Comfort) -> str:
    _ = convert(mission, folder, comfort)
    return _compared(mission, folder, comfort)


def _run(options: _Options) -> int:
    if options.what == "list":
        return _each(options.installation, "", summary)
    if options.what in {"convert", "compare"}:
        work = _converted if options.what == "convert" else _compared
        comfort = Comfort() if options.original else chosen()
        return _each(options.installation, options.campaign, lambda mission: work(mission, options.folder, comfort))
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
