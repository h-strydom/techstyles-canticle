"""Writes out the effects that name no unit until the battle: the Castle unit that you play, or a stranger's one.

Which one it is follows from your civilization and the seed of the battle, so a battle that is loaded again is the same.
"""

import json
import random
from collections.abc import Iterable, Mapping, Sequence
from functools import cache
from typing import TypedDict, cast

from crucible.civs.load import DATA, Catalogue
from crucible.civs.model import Effect, Piece

LATER = ("old_guard", "stranger", "peoples_guard")


class _Elite(TypedDict):
    research: int


@cache
def elites() -> Mapping[str, int]:
    """Give the number of the research that makes a unit Elite, by the unit, from the game's data."""
    raw = cast("dict[str, dict[str, _Elite]]", json.loads((DATA / "elites.json").read_text(encoding="utf-8")))
    return {name: each["research"] for name, each in raw["units"].items()}


def units_of(piece: Piece, version: str = "normal") -> tuple[str, ...]:
    """Give the units that a unit piece trains."""
    return tuple(name for each in piece.versions.get(version, ()) if each.do == "train" for name in each.on)


def _castle_piece(catalogue: Catalogue, civ: str) -> Piece | None:
    """Give the first unit piece of a civilization, which is its Castle's. What follows is built elsewhere or later."""
    return next((each for each in catalogue.pieces.values() if each.civ == civ and each.slot == "unit"), None)


def own_units(catalogue: Catalogue, civ: str) -> tuple[str, ...]:
    """Give the Castle unit of a civilization of the game, and its Elite."""
    piece = _castle_piece(catalogue, civ)
    return units_of(piece) if piece else ()


def strangers(catalogue: Catalogue, civ: str) -> list[tuple[str, str]]:
    """Give the unique units of others that have one plain and one Elite form."""
    found: list[tuple[str, str]] = []
    for other in sorted({each.civ for each in catalogue.pieces.values()} - {civ}):
        piece = _castle_piece(catalogue, other)
        match units_of(piece) if piece and not piece.proposed else ():
            case (plain, elite) if elite == f"Elite {plain}":
                found.append((plain, elite))
            case _:
                pass
    return found


def concrete(
    catalogue: Catalogue, effects: Iterable[Effect], civ: str, castle: Sequence[str], seed: int
) -> tuple[Effect, ...]:
    """Give the effects with the units written in. `castle` is what stands in your unit slot, else your own."""
    mine = tuple(castle) or own_units(catalogue, civ)
    plain = tuple(name for name in mine if not name.startswith("Elite "))
    found: list[Effect] = []
    for each in effects:
        if each.do not in LATER:
            found.append(each)
        elif each.do == "old_guard":
            found += [Effect("start_units", on=plain[:1], value=each.value), Effect("keep_off", on=mine)]
        elif each.do == "peoples_guard":
            found.append(Effect("gold_into", on=mine))
            found += [Effect("no_elite", on=(name,)) for name in plain if name in elites()]
        else:
            # Never one that already stands in your slot, such as one that was bought.
            others = [pair for pair in strangers(catalogue, civ) if not set(pair) & set(mine)]
            drawn = random.Random(f"{seed}:stranger").choice(others)
            found += [Effect("keep_off", on=mine), Effect("elite", on=(drawn[1],))]
    return tuple(found)
