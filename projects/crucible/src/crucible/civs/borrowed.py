"""Takes the commands of `borrowed_list` from the data of the game: `python -m crucible.civs.borrowed TREE`.

`TREE` is the file that `techtree make` writes. The result is `data/borrowed.json`. Take it anew with every version of
the game that `data/game.json` names, together with `data/elites.json`.
"""

import json
import sys
from collections.abc import Sequence
from pathlib import Path

from crucible.civs.borrowed_list import WANTED, Take, Wanted
from crucible.civs.covered import covered
from crucible.civs.load import DATA, Catalogue, load
from techtree.rules import Game
from techtree.tree import Command, Tree
from techtree.tree import load as load_tree
from techtree.walk import Player

_SET, _RESOURCE, _SWITCH, _UPGRADE, _ADD, _TIMES, _TIMES_RESOURCE, _NO_TECHNOLOGY = 0, 1, 2, 3, 4, 5, 6, 102
_ATTRIBUTE = {_SET: "cSetAttribute", _ADD: "cAddAttribute", _TIMES: "cMulAttribute"}
_CLASS = 900  # XS names a class of units by this much more than the data's number.

type Line = tuple[int, str, int, str, float]


def _line(age: int, command: Command) -> Line:
    """Write one command of the data as what a script passes to the game.

    Raises:
        ValueError: it is of a kind that no piece has needed.
    """
    kind, a, b, c, d = command.kind, command.a, command.b, command.c, command.d
    if kind in _ATTRIBUTE:
        return (age, _ATTRIBUTE[kind], a if a >= 0 else _CLASS + b, str(c), d)
    if kind == _RESOURCE:
        return (age, "cModResource", a, "cAttributeAdd" if b else "cAttributeSet", d)
    if kind == _TIMES_RESOURCE:
        return (age, "cMulResource", a, "0", d)
    if kind == _SWITCH:
        return (age, "cEnableObject", a, "cAttributeEnable" if b == 1 else "cAttributeDisable", 0)
    if kind == _UPGRADE:
        return (age, "cUpgradeUnit", a, str(b), d)
    if kind == _NO_TECHNOLOGY:
        return (age, "cDisableTech", int(d), "0", 0)
    raise ValueError(f"No command of kind {kind}.")


def _source(tree: Tree, take: Take) -> Sequence[Command]:
    return tree.people(take.source).team if isinstance(take.source, str) else tree.technologies[take.source].does


def _of(tree: Tree, wanted: Wanted) -> list[Line]:
    taken = (_line(take.age, each) for take in wanted.takes for each in _source(tree, take) if take.keep(each))
    return [*taken, *wanted.adds]


def _expected(tree: Tree, catalogue: Catalogue, name: str, wanted: Wanted, playable: frozenset[int]) -> list[Line]:
    """Give what a match has to find: every command of the data that no other effect of the piece says."""
    others = [
        effect
        for piece in catalogue.pieces.values()
        if any(each.do == "as_game" and each.stat == name for each in piece.versions["normal"])
        for effect in piece.versions["normal"]
        if (effect.do, effect.stat) != ("as_game", name)
    ]
    found = (
        _line(take.age, each)
        for take in wanted.takes
        for each in _source(tree, take)
        if take.keep(each) or not covered(tree, catalogue, others, each, playable)
    )
    return [*found, *wanted.adds]


def main(arguments: list[str] | None = None) -> None:
    """Write `data/borrowed.json` from the tree of the current game."""
    (path,) = sys.argv[1:] if arguments is None else arguments
    tree = load_tree(Path(path))
    catalogue = load()
    civs = {piece.civ for piece in catalogue.pieces.values()}
    playable = frozenset(n for civ in civs for n in Player(tree, Game(civ)).reach().things)
    rows: list[str] = []
    for name, wanted in WANTED.items():
        commands = _of(tree, wanted)
        if not commands:
            raise ValueError(f"The data has no command for {name}.")
        expects = _expected(tree, catalogue, name, wanted, playable)
        found = {"says": wanted.says, "commands": commands, "expects": expects}
        rows.append(f"  {json.dumps(name)}: {json.dumps(found)}")
    text = f'{{\n "version": {json.dumps(catalogue.game)},\n "effects": {{\n' + ",\n".join(rows) + "\n }\n}\n"
    _ = (DATA / "borrowed.json").write_text(text, encoding="utf-8")
    _ = sys.stdout.write(f"{len(rows)} borrowed effects\n")


if __name__ == "__main__":
    main()
