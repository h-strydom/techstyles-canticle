"""The command `ror-missions`."""

import argparse
import hashlib
import io
import sys
from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path

import logbook
from ror_missions.build import build
from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort, switched_on
from ror_missions.converted import compared, converted
from ror_missions.crash import logged
from ror_missions.cursor import UnreadableError
from ror_missions.documents import DamagedDocumentError, Page, campaign_slug, index, page
from ror_missions.facts import facts, summary
from ror_missions.footprints import footprints
from ror_missions.forage_ways import save as save_forage_ways
from ror_missions.game_tree import read_game_tree
from ror_missions.install import InstallError, Wishes, install, published_reminders
from ror_missions.kept import KEPT, all_missions, one_campaign, one_mission, sources
from ror_missions.news import ROOT, news, remember_installed, still_installed
from ror_missions.original_files import keep, kept_texts
from ror_missions.release import ReleaseError, release
from ror_missions.sight_ways import save as save_sight_ways
from ror_missions.suite import beaten, besieged
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.maps import TargetExistsError, planned, save
from ror_missions.suite.turned import BY_HAND
from ror_missions.tree import as_text
from ror_missions.tree_file import read_tree
from ror_missions.walled import save as save_walled
from ror_missions.walled_ways import save as save_ways
from ror_missions.wording.counts import counts
from ror_missions.wording.goals import make as make_goals
from ror_missions.wording.listen import report
from ror_missions.wording.mod import make_test
from userfolder.profile import NoProfileError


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
    wanted: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    test: str = ""
    recording: Path = Path()
    times: list[float] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    check: bool = False
    game_folder: Path | None = None
    profile: str = ""
    remove: bool = False
    dry_run: bool = False
    after_take: bool = False


def _for_players(commands: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:  # pyright: ignore[reportPrivateUsage] argparse has no public name for it
    put = commands.add_parser("install", help="put the finished campaigns into the game on this PC")
    only = "only this campaign, finished or not; can be given again"
    _ = put.add_argument("--only", dest="wanted", metavar="CAMPAIGN", action="append", default=[], help=only)
    _ = put.add_argument("--remove", action="store_true", help="take our campaigns out of the game again")
    _ = put.add_argument("--dry-run", action="store_true", help="change nothing, and say what would happen")
    _ = put.add_argument("--after-take", action="store_true", help="for after-take.sh: say less, and never fail")
    _ = put.add_argument("--game", dest="game_folder", metavar="FOLDER", type=Path, help="the folder of AoE2 DE")
    _ = put.add_argument(
        "--profile", metavar="FOLDER", default="", help="your folder in Games/Age of Empires 2 DE, or its number"
    )
    _ = commands.add_parser("release", help="give the Unreleased lines of the changelog their version, at a handover")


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
    walled = commands.add_parser("walled", help="make the test of waves against a town behind a closed wall")
    _ = walled.add_argument("folder", type=Path, help="where to save it, outside every repository")
    ways = commands.add_parser("walled-ways", help="make the test of ways to strike a closed wall")
    _ = ways.add_argument("folder", type=Path, help="where to save it, outside every repository")
    forage = commands.add_parser("forage-ways", help="make the test of ways to food far away")
    _ = forage.add_argument("folder", type=Path, help="where to save it, outside every repository")
    sight = commands.add_parser("sight-ways", help="make the test of ways to an ally who shows you nothing")
    _ = sight.add_argument("folder", type=Path, help="where to save it, outside every repository")
    goals = commands.add_parser("goals", help="make the test of the forms of objectives")
    _ = goals.add_argument("folder", type=Path, help="where to save it, outside every repository")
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
    _for_players(commands)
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
    played = (*BY_HAND, beaten.ENTRY, besieged.ENTRY)
    # A name before a colon stands for all tests that begin with it.
    every = (*ENTRIES, *played) if options.test else ENTRIES  # A map for a person only when it is asked for.
    chosen = [entry for entry in every if options.test in ("", entry.name, entry.name.partition(":")[0])]
    if not chosen:
        raise UnreadableError(
            f"No test is called {options.test}. The names: {', '.join(each.name for each in (*ENTRIES, *played))}."
        )
    for number, entries in enumerate(planned(chosen), start=1):
        target, made = save(entries, options.folder, "alone" if options.test else str(number))
        print(
            f"{target}\nSHA-256: {hashlib.sha256(target.read_bytes()).hexdigest()}\nOver after {made.seconds} seconds"
        )
        for line, entry in enumerate(entries, start=1):
            print(f"  {line:02} {entry.name}: {entry.claim}{' (has to FAIL)' if entry.broken else ''}")
    return 0


def _goals(options: _Options) -> int:
    for path in make_goals(options.folder):
        print(path)
    return 0


def _walled(options: _Options) -> int:
    for path in save_walled(options.folder):
        print(path)
    return 0


def _walled_ways(options: _Options) -> int:
    print(save_ways(options.folder))
    return 0


def _forage_ways(options: _Options) -> int:
    print(save_forage_ways(options.folder))
    return 0


def _sight_ways(options: _Options) -> int:
    for path in save_sight_ways(options.folder):
        print(path)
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
    print(build(missions, options.game, options.folder, print))
    return 0


def _install(options: _Options) -> int:
    wishes = Wishes(
        options.game_folder,
        options.profile,
        tuple(options.wanted),
        remove=options.remove,
        dry_run=options.dry_run,
        after_take=options.after_take,
    )
    for line in news() if options.after_take else ():
        print(line)
    done = _installed(wishes)
    for line in published_reminders(wishes):  # Last, so that it is seen.
        print(line)
    return done


def _release(_: _Options) -> int:
    try:
        number = release()
    except ReleaseError as problem:
        print(problem)
        return 2
    print(f"Version {number}. Commit CHANGELOG.md alone, then merge into main with --no-ff, and nothing in between.")
    return 0


def _installed(wishes: Wishes) -> int:
    try:
        done = install(wishes)
        if wishes.after_take and done == 0 and (now := remember_installed()):
            print(now)
        return done  # noqa: TRY300 the rest is about what went wrong
    except (UnreadableError, DamagedDocumentError, InstallError, NoProfileError, OSError) as problem:
        if not wishes.after_take:
            raise
        # The update itself is done, so this is not a failure of `git take`.
        logbook.failure("not installed", problem)
        why = " ".join(str(problem).split())
        print(f"Not installed: {why} When that is put right, run `git take` again. {still_installed()}".rstrip())
        return 0
    except Exception as problem:  # noqa: BLE001 a player cannot read a traceback, and the file keeps all of it
        print(logged(problem))
        return 0 if wishes.after_take else 2


_DOERS: dict[str, Callable[[_Options], int]] = {
    "rules": _rules,
    "suite": _suite,
    "keep": _keep,
    "campaign": _campaign,
    "wording": _wording,
    "goals": _goals,
    "walled": _walled,
    "walled-ways": _walled_ways,
    "forage-ways": _forage_ways,
    "sight-ways": _sight_ways,
    "counts": _counts,
    "listen": _listen,
    "install": _install,
    "release": _release,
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
        doer = converted if options.what == "convert" else compared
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


def run() -> int:
    """Run the command as typed. An install writes a log, whether `git take`, `canticle` or the player started it."""
    words = tuple(sys.argv[1:])
    if words[:1] != ("install",):
        return main()
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")
    name = "take" if "--after-take" in words else "install"
    _ = logbook.start(name, ROOT / "logs", logbook.version(ROOT), words=words)
    logbook.keep_output()
    code = main()
    logbook.event("exit", code=code)
    return code


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command. The exit code is 0 when all went well, and 2 when a file cannot be read, found or saved."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # A console on Windows does not know every letter of a name.
    try:
        return _run(_options(arguments))
    except (UnreadableError, DamagedDocumentError, TargetExistsError, InstallError, NoProfileError, OSError) as problem:
        print(problem, file=sys.stderr)
        return 2
