"""The menu. It only chooses: each entry does what the word of the same name does."""

from collections.abc import Callable

from canticle import checkout, clearing, registry
from canticle.asker import Asker, Choice
from canticle.logs import logs
from canticle.options import TYPED, Options
from canticle.parts import State
from canticle.status import status
from userfolder.kinds import Kind
from userfolder.profile import NoProfileError, find_profile, games_folder

ALL = "all"
ENTRIES = (
    Choice("install", "Install"),
    Choice("remove", "Remove"),
    Choice("clear", "Clear the game folder"),
    Choice("put-back", "Put back what was cleared"),
    Choice("update", "Update"),
    Choice("setup", "Set up for development"),
    Choice("logs", "Where the logs are"),
    Choice("leave", "Leave"),
)
KINDS = {
    Kind.SCENARIOS: "Scenarios",
    Kind.CAMPAIGNS: "Campaigns",
    Kind.DATAMODS: "Data mods",
    Kind.BANKS: "Campaign banks",
}


def installable() -> list[Choice]:
    """Each one, then all finished at once.

    The first line is what two quick Enters take, so it is neither all of them nor a published one.
    """
    things = [thing for part in registry.PARTS for thing in part.things()]
    choices: list[Choice] = []
    for thing in sorted(things, key=lambda each: (not each.finished, each.published)):
        note = "" if thing.finished else " (unfinished)"
        note += " (on the mod site)" if thing.published else ""
        choices.append(Choice(thing.title, thing.name + note))
    return [*choices, Choice(ALL, "All finished campaigns")]


def removable(states: list[State]) -> list[Choice]:
    return [Choice(state.thing.title, state.thing.name) for state in states if state.ours]


def _install(ask: Asker, options: Options) -> bool:
    chosen = ask.several("Install which?", installable())
    if not chosen:
        return False
    titles = [each for each in chosen if each != ALL]
    _ = registry.install(titles, options, everything=ALL in chosen)
    return True


def _remove(ask: Asker, options: Options) -> bool:
    try:
        profile, _ = find_profile(games_folder(), options.profile)
    except NoProfileError as problem:
        print(problem)
        return False
    choices = removable([state for part in registry.PARTS for state in part.states(profile / "mods")])
    if not choices:
        print("There is nothing of ours to remove.")
        return False
    chosen = ask.several("Remove which?", choices)
    if not chosen:
        return False
    _ = registry.remove(chosen, options)
    return True


def _clear(ask: Asker, options: Options) -> bool:
    chosen = ask.several("Clear what?", [Choice(kind, label, checked=True) for kind, label in KINDS.items()])
    if not chosen:
        return False
    _ = clearing.clear(chosen, options)
    return True


def _put_back(_ask: Asker, options: Options) -> bool:
    _ = clearing.put_back("", options)
    return True


def _set_up(_ask: Asker, options: Options) -> bool:
    _ = checkout.set_up(dry_run=options.dry_run)
    return False


# Each says whether the status may have changed.
def _logs(_ask: Asker, _options: Options) -> bool:
    _ = logs()
    return False


DOERS: dict[str, Callable[[Asker, Options], bool]] = {
    "logs": _logs,
    "install": _install,
    "remove": _remove,
    "clear": _clear,
    "put-back": _put_back,
    "setup": _set_up,
}


def _show(options: Options) -> None:
    print("\n".join(status(options)), end="\n\n", flush=True)


def menu(ask: Asker, options: Options) -> int:
    _show(options)
    while True:
        chosen = ask.one("What now?", ENTRIES)
        if chosen in {None, "leave"}:
            return 0
        if chosen == "update":
            done = checkout.update(dry_run=options.dry_run)
            if done or options.dry_run:
                continue
            # The code that runs here is the old one now.
            print(f"For the menu of the new version, start it again: {TYPED}")
            return 0
        if chosen and DOERS[chosen](ask, options):
            print()
            _show(options)
