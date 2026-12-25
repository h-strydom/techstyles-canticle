"""The command `techtree`."""

import argparse
import sys
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

from techtree import game_data, witness
from techtree.limits import check, why_never
from techtree.plan import plan_for
from techtree.rules import Game
from techtree.switches import Switch, of_player, switch, together
from techtree.tree import BUILDING, Tree, UnknownNameError, UnreadableError, load
from techtree.trunks import falls, forbid, never
from techtree.unread import unread
from techtree.walk import Player, Start
from techtree.words import joined, label, not_looked_at, paid, told

HOME = Path.home() / ".local" / "share" / "canticle" / "techtree"
NOBODY = "nobody"
SHOWN = 5  # So many ways to forbid something are printed.


class _Options(argparse.Namespace):
    what: str = ""
    installation: Path = Path()
    public: Path | None = None
    data: Path = HOME
    game: str = "aoe2-de"
    people: str = NOBODY
    targets: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    age: int = 0
    standing: list[str] | None = None
    nomad: bool = False
    finished: bool = False
    ally: list[str] = []  # noqa: RUF012 as above
    off: list[str] = []  # noqa: RUF012 as above
    forbidden: list[str] = []  # noqa: RUF012 as above
    meant: list[str] = []  # noqa: RUF012 as above


def _about_a_player(parser: argparse.ArgumentParser) -> None:
    _ = parser.add_argument("people", help=f"a civilization, or {NOBODY} for one without bonuses that lacks nothing")
    _ = parser.add_argument("--age", type=int, default=0, help="the age at the start, from 0")
    _ = parser.add_argument("--standing", action="append", help="what stands at the start beside the villager")
    _ = parser.add_argument("--nomad", action="store_true", help="only a villager at the start, no town center")
    _ = parser.add_argument("--finished", action="store_true", help="he starts with all technologies done")
    _ = parser.add_argument("--ally", action="append", default=[], help="a civilization whose team bonus he gets")
    _ = parser.add_argument("--off", action="append", default=[], help="a name, or thing:87, or technology:100")


def _options(arguments: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="techtree", description="The technology trees of AoE2 DE and Return of Rome.")
    _ = parser.add_argument("--game", choices=list(game_data.GAMES), default="aoe2-de")
    _ = parser.add_argument("--data", type=Path, default=HOME, help="the folder with the files that `make` writes")
    commands = parser.add_subparsers(dest="what", required=True)
    make = commands.add_parser("make", help="read both games from an installation of AoE2 DE")
    _ = make.add_argument("installation", type=Path)
    compare = commands.add_parser("compare", help="compare with the tree pages of the game, and with public data")
    _ = compare.add_argument("installation", type=Path)
    _ = compare.add_argument("--public", type=Path, help="data.json of the project aoe2techtree")
    _about_a_player(commands.add_parser("reach", help="say what a player can come to have"))
    _about_a_player(commands.add_parser("trunks", help="say for each building what falls with it"))
    limits = commands.add_parser("check", help="look for mistakes in what is off")
    _about_a_player(limits)
    _ = limits.add_argument("--forbidden", action="append", default=[], help="what he must not be able to have")
    _ = limits.add_argument(
        "--meant", action="append", default=[], help="a building of which only single things are off"
    )
    for name, text in (("forbid", "find what to switch off"), ("way", "find a cheap way to something")):
        with_targets = commands.add_parser(name, help=text)
        _about_a_player(with_targets)
        _ = with_targets.add_argument("targets", nargs="+")
    return parser.parse_args(arguments, _Options())


def _switches(tree: Tree, names: Iterable[str]) -> list[Switch]:
    return [switch(tree, name) for name in names]


def _player(tree: Tree, options: _Options) -> Player:
    if not 0 <= options.age < len(tree.ages):
        raise UnknownNameError(f"{tree.game} has the ages 0 to {len(tree.ages) - 1}.")
    standing = None if options.standing is None and not options.nomad else (tree.villagers[0],)
    if standing:
        first = [min(each.off.things) for each in _switches(tree, options.standing or ()) if each.off.things]
        standing += tuple(tree.center if number == tree.foundation else number for number in first)
        if not options.nomad:
            standing += (tree.center,)
    people = "" if options.people == NOBODY else options.people
    start = Start(options.age, standing, finished=options.finished)
    return Player(tree, Game(people, tuple(options.ally)), start)


def _groups(names: dict[str, tuple[str, ...]]) -> None:
    for group, each in names.items():
        if each:
            print(f"  {group}: {', '.join(each)}")


def _reach(player: Player, options: _Options) -> int:
    reach = player.reach(together(_switches(player.tree, options.off)))
    print(f"Up to the {player.tree.ages[reach.age].name}:")
    _groups(reach.names())
    for numbers in player.rules.choices():
        if set(numbers) <= reach.technologies:
            print(f"  only one of: {', '.join(player.tree.technologies[n].name for n in numbers)}")
    return 0


def _trunks(player: Player, _: _Options) -> int:
    for each in of_player(player):
        if each.group == BUILDING:
            print(f"{each.name}:")
            _groups(falls(player, each.off, (each,)))
    return 0


def _forbid(player: Player, options: _Options) -> int:
    targets = _switches(player.tree, options.targets)
    impossible = never(player, targets)
    for each in impossible:
        print(f"{each.name}: {why_never(player, each)}.")
    if len(impossible) == len(targets):
        return 0
    cuts = forbid(player, targets)
    if not cuts:
        print("Nothing small forbids that.")
        return 1
    for cut in cuts[:SHOWN]:
        numbers = [f"thing:{n}" for n in sorted(cut.off.things)] + [
            f"technology:{n}" for n in sorted(cut.off.technologies)
        ]
        print(f"{joined(each.name for each in cut.switches)} ({', '.join(numbers)}). With it falls:")
        _groups(cut.falls)
        if not any(cut.falls.values()):
            print("  nothing else")
    if len(cuts) > SHOWN:
        print(f"There are {len(cuts) - SHOWN} more, with which more falls.")
    return 0


def _check(player: Player, options: _Options) -> int:
    lists = (_switches(player.tree, names) for names in (options.off, options.forbidden, options.meant))
    problems = check(player, *lists)
    for each in problems:
        print(f"{'REFUSED' if each.refused else 'note'} ({each.kind}): {each.text}")
    return 1 if any(each.refused for each in problems) else 0


def _way(player: Player, options: _Options) -> int:
    closed = together(_switches(player.tree, options.off))
    best = plan_for(player, _switches(player.tree, options.targets), closed)
    if best is None:
        print("There is no way.")
        return 1
    for step in best.steps:
        name = label(player.tree, step.rule.gives)
        print(f"{step.begins:5} to {step.ends:5}: {name}, {told(player.tree, step.rule)}, {paid(step.cost)}")
    print(f"{paid(best.cost)}. Not before {best.seconds} seconds, and gathering takes longer.")
    return 0


def _make(options: _Options) -> int:
    for game in game_data.GAMES:
        tree = game_data.read(options.installation, game)
        path = options.data / f"{game}.json"
        tree.save(path)
        counts = f"{len(tree.peoples)} civilizations, {len(tree.things)} things, {len(tree.technologies)} technologies"
        print(f"{path}: {counts}")
    return 0


def _compare(tree: Tree, options: _Options) -> int:
    lists = {"The tree pages of the game": witness.pages_of_the_game(options.installation, tree)}
    if options.public:
        lists["The public data"] = witness.public_data(options.public)
    for title, says in lists.items():
        found = witness.compare(tree, says)
        silent = [name for name in tree.peoples if name not in says]
        print(f"{title}: {len(found)} differences")
        if silent:
            print(f"  says nothing about: {', '.join(silent)}")
        for each in found:
            side = "the data has it, the list not" if each.we_have else "the list has it, the data not"
            print(f"  {each.what}:{each.number} {each.name}, {side}: {', '.join(each.peoples)}")
    return 0


ABOUT_A_PLAYER: dict[str, Callable[[Player, _Options], int]] = {
    "reach": _reach,
    "trunks": _trunks,
    "forbid": _forbid,
    "check": _check,
    "way": _way,
}


def _answer(tree: Tree, options: _Options) -> int:
    player = _player(tree, options)
    result = ABOUT_A_PLAYER[options.what](player, options)
    if options.what != "check":  # It has them among its notes.
        for text in unread(player, together(_switches(tree, options.off))):
            print(text)
    print(not_looked_at(with_allies=bool(options.ally)))
    return result


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command.

    Returns:
        0 when all went well. 1 when `check` refuses something, or there is no way or no small cut. 2 when a file cannot
        be read, or a name is unknown.
    """
    options = _options(arguments)
    try:
        if options.what == "make":
            return _make(options)
        tree = load(options.data / f"{options.game}.json")
        if options.what == "compare":
            return _compare(tree, options)
        return _answer(tree, options)
    except (UnreadableError, UnknownNameError) as problem:
        print(problem, file=sys.stderr)
        return 2
