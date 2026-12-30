"""The command `canticle`."""

import io
import sys
from collections.abc import Callable, Sequence

from canticle import checkout, clearing, registry
from canticle.arguments import Typed, parse
from canticle.asker import Terminal
from canticle.menu import ALL, menu
from canticle.names import UnknownNameError, matched_all
from canticle.options import TYPED
from canticle.status import status
from userfolder.profile import NoProfileError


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
}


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
        print(problem)
        return 2
