"""The written rules that the costs and the rooms follow. `__main__.py` writes what they give into the data.

Cost: a third of the price in shards, kept within the range of the kind. So the middle price, 60, is 20. A piece
without a price in shards, as every unique unit, takes the middle of its kind: 30 for a unit and 20 otherwise. A
correction by hand stands above both.

Extra for a higher version: the cost of the piece once for each time its number grows beyond that of Normal
(`growth.py`), at least 10 for Improved and 20 for Perfect, and Perfect no less than Improved. A correction by hand
stands above the rule.

Room: what a civilization lacks is counted as the names of units and technologies that more than half of the
civilizations can have and it cannot. Buildings are left out, as some are only replaced by another. The one that lacks
least has 40, the one that lacks most 70, and the others lie evenly between.
"""

from collections import Counter
from collections.abc import Mapping, Sequence

from crucible.civs.load import Catalogue
from crucible.civs.model import VERSIONS, Piece
from crucible.complexity.growth import growth
from crucible.complexity.load import Correction
from techtree.rules import Game
from techtree.tree import BUILDING, Tree
from techtree.walk import Player

KINDS = {"bonus": (10, 40), "team": (10, 30), "technology": (10, 40), "unit": (20, 40)}
_MIDDLE = {"bonus": 20, "team": 20, "technology": 20, "unit": 30}
_SHARDS_EACH = 3
_LEAST_ROOM, _MOST_ROOM = 40, 70
_LEAST_EXTRA = {"improved": 10, "perfect": 20}


def _cost(slot: str, shards: int | None) -> int:
    if shards is None:
        return _MIDDLE[slot]
    low, high = KINDS[slot]
    return min(max(round(shards / _SHARDS_EACH), low), high)


def costs(
    pieces: Mapping[str, Piece], shards: Mapping[str, int], corrections: Mapping[str, Correction]
) -> dict[str, int]:
    return {
        key: corrections[key].cost if key in corrections else _cost(piece.slot, shards.get(key))
        for key, piece in pieces.items()
    }


def _extras(catalogue: Catalogue, piece: Piece, cost: int, corrections: Mapping[str, Correction]) -> dict[str, int]:
    found: dict[str, int] = {}
    for version in VERSIONS[1:]:
        if version not in piece.versions:
            continue
        by_rule = max(_LEAST_EXTRA[version], round(cost * (growth(catalogue, piece, version) - 1)), *found.values())
        by_hand = corrections.get(f"{piece.key}:{version}")
        found[version] = by_hand.cost if by_hand else by_rule
    return found


def extras(
    catalogue: Catalogue, costs: Mapping[str, int], corrections: Mapping[str, Correction]
) -> dict[str, dict[str, int]]:
    """Give what each higher version takes on top of its piece, by the key of the piece."""
    found = {key: _extras(catalogue, piece, costs[key], corrections) for key, piece in catalogue.pieces.items()}
    return {key: each for key, each in found.items() if each}


def room_of(lacks: int, fewest: int, most: int) -> int:
    return _LEAST_ROOM + round((_MOST_ROOM - _LEAST_ROOM) * (lacks - fewest) / (most - fewest))


def _reach(tree: Tree, civ: str) -> set[str]:
    names = Player(tree, Game(people=civ)).reach().names()
    return {name for group, found in names.items() if group != BUILDING for name in found}


def lacks(tree: Tree, civs: Sequence[str]) -> dict[str, int]:
    reached = {civ: _reach(tree, civ) for civ in civs}
    have = Counter(name for found in reached.values() for name in found)
    common = {name for name, count in have.items() if count > len(civs) / 2}
    return {civ: len(common - found) for civ, found in reached.items()}
