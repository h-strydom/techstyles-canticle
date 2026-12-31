"""Writes the data of complexity from the rules in `work_out.py`.

`uv run python -m crucible.complexity costs` after a change of a rule, a piece or a correction.
`uv run python -m crucible.complexity rooms TREE` with each version of the game, where `TREE` is the file that
`techtree make` writes.
"""

import argparse
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import cast

from crucible.civs.load import load as load_pieces
from crucible.complexity.load import DATA, load_corrections, load_extra_corrections, load_shards
from crucible.complexity.work_out import costs, extras, lacks, room_of
from techtree.tree import load as load_tree


def _write(name: str, text: str) -> None:
    _ = (DATA / name).write_text(text, encoding="utf-8")


def _object(found: Mapping[str, object]) -> str:
    rows = ",\n".join(f" {json.dumps(key)}: {json.dumps(each)}" for key, each in sorted(found.items()))
    return f"{{\n{rows}\n}}\n"


def _costs() -> None:
    catalogue = load_pieces()
    found = costs(catalogue.pieces, load_shards(), load_corrections())
    _write("costs.json", _object(found))
    _write("extras.json", _object(extras(catalogue, found, load_extra_corrections())))


def _rooms(path: Path) -> None:
    catalogue = load_pieces()
    civs = sorted({piece.civ for piece in catalogue.pieces.values()})
    found = lacks(load_tree(path), civs)
    fewest, most = min(found.values()), max(found.values())
    rows = ",\n".join(
        f'  {json.dumps(civ)}: {{"lacks": {found[civ]}, "room": {room_of(found[civ], fewest, most)}}}' for civ in civs
    )
    _write("rooms.json", f'{{\n "version": {json.dumps(catalogue.game)},\n "civs": {{\n{rows}\n }}\n}}\n')


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m crucible.complexity")
    _ = parser.add_argument("what", choices=("costs", "rooms"))
    _ = parser.add_argument("tree", type=Path, nargs="?")
    given = parser.parse_args(arguments)
    tree = cast("Path | None", given.tree)
    if cast("str", given.what) == "costs":
        _costs()
    elif tree is None:
        parser.error("rooms needs the file of the tree")
    else:
        _rooms(tree)


if __name__ == "__main__":
    main()
