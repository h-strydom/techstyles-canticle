"""The command `ror-missions`."""

import argparse
import hashlib
import io
import sys
from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path

from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort, switched_on
from ror_missions.compare import compare
from ror_missions.cursor import UnreadableError
from ror_missions.documents import DamagedDocumentError, Page, campaign_slug, index, page
from ror_missions.facts import facts, summary
from ror_missions.footprints import footprints
from ror_missions.game_tree import read_game_tree
from ror_missions.kept import KEPT, all_missions, load, one_campaign, one_mission, sources
from ror_missions.layout import ENDING, convert, short_name, triggers_of, wanted
from ror_missions.mod import Campaign, check, make
from ror_missions.original_files import keep, kept_texts
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.maps import TargetExistsError, planned, save
from ror_missions.tree import as_text
from ror_missions.tree_file import read_tree
from ror_missions.wording.counts import counts
from ror_missions.wording.listen import report
from ror_missions.wording.mod import make_test
from ror_missions.written import read_written


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    campaign: str = ""
    number: int = 0
    original: bool = False
    folder: Path = Path()
    data: Path = Path()
    game: Path = Path()
    only: str = ""
    test: str = ""
    recording: Path = Path()
    times: list[float] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    check: bool = False


def _from(command: argparse.ArgumentParser) -> None:
    _ = command.add_argument(
        "--from",
        dest="installation",
        metavar="INSTALLATION",
        type=Path,
        default=KEPT,
        help="read the missions there, and not in this repository: an installed AoE1 DE, or what `keep` saved",
    )


def _for_documents(commands: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:  # pyright: ignore[reportPrivateUsage] argparse has no public name for it
    """Add the commands that write files of this repository."""
    rules = commands.add_parser("rules", help="write the facts of all missions into their rules documents")
    _from(rules)
    _ = rules.add_argument("folder", type=Path, help="the folder with the documents")
    _ = rules.add_argument(
        "--only", metavar="CAMPAIGN", default="", help="leave the documents of other campaigns alone"
    )
    _ = rules.add_argument("--check", action="store_true", help="write nothing, and fail when a document differs")
    tree = commands.add_parser("tree", help="write the technology tree of the original, which the rules use")
    _ = tree.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Data in it")
    _ = tree.add_argument("folder", type=Path, help="the file to write, original_tree.json")
    _ = tree.add_argument("--check", action="store_true", help="write nothing, and fail when the file differs")


def _for_wording(commands: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:  # pyright: ignore[reportPrivateUsage] argparse has no public name for it
    words = commands.add_parser("wording", help="make the test of what the game shows of formatted text")
    _ = words.add_argument("game", type=Path, help="the folder of the installed AoE2 DE, which has the book")
    _ = words.add_argument("folder", type=Path, help="where to save it, outside every repository")
    count = commands.add_parser("counts", help="count what the makers write in the texts of the game")
    _ = count.add_argument("game", type=Path, help="the folder of the installed AoE2 DE")
    listen = commands.add_parser("listen", help="say what the sound did in a recording of the show of three slides")
    _ = listen.add_argument("recording", type=Path, help="a WAV of the game's sound output, with samples of 16 bits")
    _ = listen.add_argument(
        "times", type=float, nargs="*", help="seconds at which slide 2 and 3 appeared, and at which the show was left"
    )


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="ror-missions", description="The missions of AoE1 DE for Return of Rome.")
    commands = parser.add_subparsers(dest="what", required=True)
    listing = commands.add_parser("list", help="read every mission, and print a line for each")
    show = commands.add_parser("facts", help="print players, objects, map and victory of one mission")
    build = commands.add_parser("convert", help="save every mission as a scenario of Return of Rome, and compare each")
    look = commands.add_parser("compare", help="compare scenarios of Return of Rome with their originals")
    for each in (build, look):
        _ = each.add_argument("--campaign", default="", help="only campaigns with this in their name")
    for each in (listing, show, build, look):
        _from(each)
    _ = show.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = show.add_argument("number", type=int, help="the number of the mission")
    for each in (build, look):
        _ = each.add_argument("--original", action="store_true", help="without our comfort (comfort.md)")
        _ = each.add_argument("folder", type=Path, help="where the scenarios are, outside every repository")
    whole = commands.add_parser("campaign", help="make a campaign for the game's local mods, with screen and intros")
    _ = whole.add_argument("campaign", help="the name of the campaign, or a part of it")
    _ = whole.add_argument(
        "game", type=Path, help="the folder of the installed AoE2 DE, which has the picture of the book"
    )
    _ = whole.add_argument("folder", type=Path, help="where the mod is saved, outside every repository")
    _for_documents(commands)
    _for_wording(commands)
    game = commands.add_parser("game-tree", help="write the technology tree of Return of Rome, which the limits use")
    _ = game.add_argument("installation", type=Path, metavar="data", help="empires2_x2_p1.dat of Return of Rome")
    _ = game.add_argument("folder", type=Path, help="the file to write, tree.json")
    _ = game.add_argument("--check", action="store_true", help="write nothing, and fail when the file differs")
    ways = commands.add_parser("footprints", help="write what stands in the way in both games")
    _ = ways.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Data in it")
    _ = ways.add_argument("data", type=Path, help="empires2_x2_p1.dat of Return of Rome")
    _ = ways.add_argument("folder", type=Path, help="the file to write, footprints.json")
    _ = ways.add_argument("--check", action="store_true", help="write nothing, and fail when the file differs")
    keeps = commands.add_parser("keep", help="save the files of AoE1 DE that the repository holds")
    _ = keeps.add_argument("installation", type=Path, help="the folder of AoE1 DE, with Assets, Content and Data in it")
    _ = keeps.add_argument("folder", type=Path, help="where to save them, borrowed/aoe1-de")
    suite = commands.add_parser("suite", help="save the maps with all our tests of Return of Rome")
    _ = suite.add_argument("folder", type=Path, help="where to save them")
    _ = suite.add_argument("--test", default="", help="only the test of this name, alone on a small map")
    return parser.parse_args(arguments, _Options())


def _each(installation: Path, campaign: str, work: Callable[[Mission], str]) -> int:
    """Do the work for all missions, and print what it says. One that goes wrong does not stop the others."""
    done, problems = 0, 0
    for name, missions in sources(installation).items():
        try:
            for mission in missions():
                if campaign.casefold() not in mission.campaign.casefold():
                    continue
                try:
                    print(work(mission))
                    done += 1
                except (UnreadableError, OSError) as problem:
                    problems += 1
                    print(f"{mission.campaign} {mission.number}: {problem}", file=sys.stderr)
        except (UnreadableError, OSError) as problem:
            problems += 1
            print(f"{name}: {problem}", file=sys.stderr)
    print(f"{done} missions without a problem, {problems} problems")
    return 2 if problems or not done else 0


def _compared(mission: Mission, folder: Path, comfort: Comfort, texts: dict[int, str]) -> str:
    """Compare one mission, and keep the list of its differences beside the scenario."""
    name = short_name(mission)
    path = folder / f"{name}{ENDING}"
    original = load(mission)
    asked = wanted(original, name, comfort)
    found = compare(asked, read_written(path), triggers_of(original, name, comfort, texts))
    lines = [f"exception: {count} x {change}" for change, count in sorted(found.left_out.items())]
    lines += [f"substitute: {count} x {change}" for change, count in sorted(found.substitutes.items())]
    lines += [f"note: {note}" for note in found.notes]
    lines += [
        f"comfort: player {new.number} has a population limit of {new.population}, and not {old.population}"
        for old, new in zip(original.players, asked.players, strict=True)
        if old.population != new.population
    ]
    lines += [
        f"change: player {old.number} {what}"
        for old, new in zip(original.players, asked.players, strict=True)
        for what, differs in (
            (f"sees the others as {new.stances}, and not {old.stances}", old.stances != new.stances),
            ("may not build a Wonder", old.switched_off != new.switched_off),
        )
        if differs
    ]
    if name in comfort.conquest:
        lines.append(f"comfort: the defeat of the players {comfort.conquest[name]} wins")
    _ = path.with_suffix(".differences.txt").write_text("\n".join([*lines, *found.wrong, ""]), encoding="utf-8")
    if found.wrong:
        raise UnreadableError(f"{len(found.wrong)} things are wrong. The first: {found.wrong[0]}")
    objects = f"{found.kept} objects kept, {found.left_out.total()} exceptions"
    return f"{mission.campaign} {mission.number}: {found.tiles} tiles, {objects}"


def _converted(mission: Mission, folder: Path, comfort: Comfort, texts: dict[int, str]) -> str:
    _ = convert(mission, folder, comfort, texts)
    return _compared(mission, folder, comfort, texts)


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
    missions = all_missions(options.installation)
    chosen = [each for each in missions if options.only in ("", campaign_slug(each.campaign))]
    if not chosen:
        raise UnreadableError(f"No campaign is called {options.only}. Use the name of its folder.")
    problems = sum(_settle(page(mission, options.folder), check=options.check) for mission in chosen)
    problems += _settle(index(missions, options.folder), check=options.check)
    print(f"{len(chosen)} documents, {problems} problems")
    return 2 if problems else 0


def _suite(options: _Options) -> int:
    chosen = [entry for entry in ENTRIES if options.test in ("", entry.name)]
    if not chosen:
        raise UnreadableError(
            f"No test is called {options.test}. The names: {', '.join(each.name for each in ENTRIES)}."
        )
    for number, entries in enumerate(planned(chosen), start=1):
        target, made = save(entries, options.folder, "alone" if options.test else str(number))
        print(
            f"{target}\nSHA-256: {hashlib.sha256(target.read_bytes()).hexdigest()}\nOver after {made.seconds} seconds"
        )
        for line, entry in enumerate(entries, start=1):
            print(f"  {line:02} {entry.name}: {entry.claim}{' (has to FAIL)' if entry.broken else ''}")
    return 0


def _wording(options: _Options) -> int:
    for path in make_test(options.game, options.folder):
        print(path)
    return 0


def _counts(options: _Options) -> int:
    for line in counts(options.game):
        print(line)
    return 0


def _listen(options: _Options) -> int:
    for line in report(options.recording, options.times):
        print(line)
    return 0


def _keep(options: _Options) -> int:
    count, weight = keep(options.installation, options.folder)
    print(f"{count} files, {weight / 1e6:.1f} MB")
    return 0


def _campaign(options: _Options) -> int:
    """Make the scenarios beside the mod, and then the mod."""
    missions = one_campaign(all_missions(KEPT), options.campaign)
    check(missions[0].campaign, options.game)
    texts, comfort = kept_texts(KEPT), switched_on()
    for mission in missions:
        print(_converted(mission, options.folder / "scenarios", comfort, texts))
    scenarios = tuple(options.folder / "scenarios" / f"{short_name(mission)}{ENDING}" for mission in missions)
    print(make(Campaign(missions[0].campaign, missions, scenarios), texts, (KEPT, options.game), options.folder))
    return 0


_DOERS: dict[str, Callable[[_Options], int]] = {
    "rules": _rules,
    "suite": _suite,
    "keep": _keep,
    "campaign": _campaign,
    "wording": _wording,
    "counts": _counts,
    "listen": _listen,
}
_WRITERS: dict[str, Callable[[_Options], str]] = {
    "tree": lambda options: as_text(read_tree(options.installation)),
    "game-tree": lambda options: read_game_tree(options.installation),
    "footprints": lambda options: footprints(options.installation, options.data),
}


def _run(options: _Options) -> int:
    if options.what == "list":
        return _each(options.installation, "", summary)
    if options.what in {"convert", "compare"}:
        comfort = Comfort() if options.original else switched_on()
        doer = _converted if options.what == "convert" else _compared
        work = partial(doer, folder=options.folder, comfort=comfort, texts=kept_texts(options.installation))
        return _each(options.installation, options.campaign, work)
    if options.what in _WRITERS:
        text = _WRITERS[options.what](options)
        return 2 if _settle(Page(options.folder, text), check=options.check) else 0
    if options.what in _DOERS:
        return _DOERS[options.what](options)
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
