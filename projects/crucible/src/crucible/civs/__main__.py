"""`python -m crucible.civs cards|ways|compare|page|costs`: what the pieces say, how to do them, what differs."""

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import cast

from crucible.civs.costs import bases, prices, table
from crucible.civs.delivery import of_version
from crucible.civs.load import DATA, Catalogue, load
from crucible.civs.model import VERSIONS, Piece
from crucible.civs.official import SAME, compare, names_not_in
from crucible.civs.page import page
from crucible.civs.words import Words
from techtree.tree import load as load_tree

TREE = Path.home() / ".local/share/canticle/techtree/aoe2-de.json"


def _cards(catalogue: Catalogue, pieces: list[Piece]) -> None:
    words = Words(catalogue)
    for piece in pieces:
        for version in VERSIONS:
            if version in piece.versions:
                _say(f"{piece.key} {version}: {words.card(piece, version)}")


def _ways(pieces: list[Piece]) -> None:
    counted: Counter[str] = Counter()
    for piece in pieces:
        for version in piece.versions:
            way = of_version(piece, version)
            counted[way.way.name] += 1
            _say(f"{piece.key} {version}: {way.way.name} ({way.basis}) {way.why}")
    _say(", ".join(f"{name} {count}" for name, count in counted.most_common()))


def _differences(catalogue: Catalogue, civ: str, tree: Path) -> None:
    read = load_tree(tree)
    for name in names_not_in(read, catalogue):
        _say(f"not in the tree: {name}")
    found = [each for each in compare(read, catalogue) if each.piece.startswith(civ)]
    for each in found:
        if each.what != SAME:
            _say(f"{each.piece}: {each.what}: {each.text}")
    _say(", ".join(f"{what} {count}" for what, count in Counter(e.what for e in found).most_common()))


def main(arguments: list[str] | None = None) -> int:
    """Run one of the commands."""
    parser = argparse.ArgumentParser(prog="crucible.civs")
    _ = parser.add_argument("command", choices=("cards", "ways", "compare", "page", "costs"))
    _ = parser.add_argument("--out", type=Path, default=Path("pieces.html"), help="where `page` writes")
    _ = parser.add_argument("civ", nargs="?", default="", help="only this civilization")
    _ = parser.add_argument("--tree", type=Path, default=TREE, help="the file that `techtree make` wrote")
    options = parser.parse_args(arguments)
    values = cast("dict[str, object]", vars(options))
    command, civ, tree = str(values["command"]), str(values["civ"]).lower(), Path(str(values["tree"]))
    catalogue = load()
    pieces = [each for each in catalogue.pieces.values() if each.civ.lower().startswith(civ)]
    if command == "costs":
        read = load_tree(tree)
        _ = (DATA / "costs.json").write_text(table(read, catalogue), encoding="utf-8")
        _ = (DATA / "prices.json").write_text(prices(read, catalogue), encoding="utf-8")
        _ = (DATA / "bases.json").write_text(bases(read), encoding="utf-8")
    elif command == "page":
        out = Path(str(values["out"]))
        _ = out.write_text(page(catalogue), encoding="utf-8")
        _say(f"written: {out}")
    elif command == "cards":
        _cards(catalogue, pieces)
    elif command == "ways":
        _ways(pieces)
    else:
        _differences(catalogue, civ, tree)
    return 0


def _say(text: str) -> None:
    _ = sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
