"""The command `canticle`."""

import contextlib
import io
import sys
from collections.abc import Callable, Sequence

import logbook
from canticle import checkout, clearing, registry
from canticle.arguments import Typed, parse
from canticle.asker import Terminal
from canticle.logs import LOGS, logs
from canticle.menu import ALL, menu
from canticle.names import UnknownNameError, matched_all
from canticle.options import TYPED
from canticle.status import status
from ror_missions.news import ROOT
from userfolder.profile import NoProfileError, games_folder


def _status(typed: Typed) -> int:
    print("\n".join(status(typed.options())))
    return 0


def _named(typed: Typed) -> int:
    """Install or remove, after the names are understood."""
    things = [thing for part in registry.PARTS for thing in part.things()]
    titles = [thing.title for thing in things]
    everything = typed.all or ALL in typed.names
    wanted = matched_all([name for name in typed.names if name != ALL], titles)
    if not (wanted or everything):
        print(f"Name one or more, or add --all. There are: {', '.join(thing.name for thing in things)}.")
        return 2
    action = registry.install if typed.what == "install" else registry.remove
    return action(wanted, typed.options(), everything=everything)


def _clear(typed: Typed) -> int:
    flags = [flag for flag, given in (("--official", typed.official), ("--unknown", typed.unknown)) if given]
    return clearing.clear([*typed.names, *flags], typed.options())


def _dev(_: Typed) -> int:
    print("\n".join(checkout.developer_commands()))
    return 0


def _menu(typed: Typed) -> int:
    if sys.stdin.isatty() and sys.stdout.isatty():
        return menu(Terminal(), typed.options())
    _ = _status(typed)
    print(f"\nThe words: {TYPED} --help")
    return 0


DOERS: dict[str, Callable[[Typed], int]] = {
    "": _menu,
    "status": _status,
    "install": _named,
    "remove": _named,
    "clear": _clear,
    "put-back": lambda typed: clearing.put_back(typed.folder, typed.options()),
    "update": lambda typed: checkout.update(dry_run=typed.dry_run),
    "setup": lambda typed: checkout.set_up(dry_run=typed.dry_run),
    "dev": _dev,
    "logs": lambda typed: logs(typed.folder),
}


def run() -> int:
    """Start the log of this run, and do what was typed."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")
    _ = logbook.start("canticle", LOGS, logbook.version(ROOT), words=tuple(sys.argv[1:]))
    logbook.keep_output()
    with contextlib.suppress(OSError):
        logbook.event("folders", repository=ROOT, games=games_folder())
    code = main()
    logbook.event("exit", code=code)
    return code


def main(arguments: Sequence[str] | None = None) -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # A console on Windows does not know every letter of a name.
    typed = parse(arguments)
    try:
        return DOERS[typed.what or ""](typed)
    except KeyboardInterrupt:
        print("Stopped.")
        return 130
    except (UnknownNameError, NoProfileError, OSError) as problem:
        logbook.failure("stopped", problem)
        print(problem)
        return 2
