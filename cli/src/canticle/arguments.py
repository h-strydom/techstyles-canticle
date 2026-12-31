"""The words and options of the command line."""

import argparse
from collections.abc import Sequence

from canticle.options import TYPED, Options

HELP = """\
Installs and removes the parts of Canticle, and clears the game. Without a word it opens a menu.

examples:
  uv run canticle                          status and menu
  uv run canticle status
  uv run canticle install egypt            one or more names, finished or not
  uv run canticle install --all            all finished campaigns
  uv run canticle remove hittites          or remove --all
  uv run canticle clear                    or clear scenarios campaigns datamods banks
  uv run canticle put-back                 what the last clear took out
  uv run canticle update                   what git take does
  uv run canticle setup                    for development, and: canticle dev
  uv run canticle logs                     where the logs are; with a FOLDER, a copy goes there too
"""


class Typed(argparse.Namespace):
    what: str = ""
    names: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    all: bool = False
    folder: str = ""
    official: bool = False
    unknown: bool = False
    dry_run: bool = False
    game: str = ""
    profile: str = ""

    def options(self) -> Options:
        return Options(self.dry_run, self.game, self.profile)


def _shared() -> argparse.ArgumentParser:
    """Return the options that may stand before or after the word."""
    shared = argparse.ArgumentParser(add_help=False, argument_default=argparse.SUPPRESS)
    _ = shared.add_argument("--dry-run", action="store_true", help="change nothing, and say what would happen")
    _ = shared.add_argument("--game", metavar="FOLDER", help="the folder of AoE2 DE, when it is not found")
    _ = shared.add_argument("--profile", metavar="NUMBER", help="your user folder, by number or path")
    return shared


def parse(arguments: Sequence[str] | None) -> Typed:
    shared = _shared()
    parser = argparse.ArgumentParser(
        prog="canticle",
        usage=f"{TYPED} [word] [names] [options]",
        description=HELP,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        parents=[shared],
    )
    words = parser.add_subparsers(dest="what", title="words", metavar="word", prog=TYPED)

    def word(name: str, text: str) -> argparse.ArgumentParser:
        return words.add_parser(name, help=text, description=text, parents=[shared])

    _ = word("status", "what is installed, and in which version")
    for name, text in (("install", "put campaigns into the game"), ("remove", "take our campaigns out of the game")):
        one = word(name, text)
        _ = one.add_argument("names", nargs="*", metavar="NAME", help="such as egypt or hittites")
        _ = one.add_argument("--all", action="store_true", help="all finished" if name == "install" else "all of ours")
    clear = word("clear", "move scenarios, campaigns, data mods and banks out of the game")
    _ = clear.add_argument("names", nargs="*", metavar="KIND", help="scenarios, campaigns, datamods, banks or all")
    _ = clear.add_argument("--official", action="store_true", help="banks: also of the game's own campaigns")
    _ = clear.add_argument("--unknown", action="store_true", help="banks: also of campaigns that are not found")
    back = word("put-back", "put back what was cleared")
    _ = back.add_argument("folder", nargs="?", metavar="FOLDER", help="a dated folder, when not the last one")
    _ = word("update", "take the new version and install it")
    _ = word("setup", "set this copy up for development")
    _ = word("dev", "list the commands for development")
    logs = word("logs", "say where the logs are, or choose a folder that gets a copy")
    _ = logs.add_argument("folder", nargs="?", metavar="FOLDER", help='such as a network drive; "default" for none')
    return parser.parse_args(arguments, Typed())
