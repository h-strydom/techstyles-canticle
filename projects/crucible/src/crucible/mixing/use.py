"""Whether a piece gives a mixed civilization anything."""

import math

from crucible.civs.ladder import Key
from crucible.civs.model import Effect, Piece
from crucible.civs.words import BRINGS, Words
from crucible.mixing.places import Place
from crucible.mixing.stock import Stock

# What is there or is not: a second time gives nothing more.
_ONCE = ("train", "units_available", "buildings_available", "start_techs", "no_houses", "reveal")


def _named(words: Words, effects: tuple[Effect, ...]) -> set[str]:
    return {name for each in effects for name in words.targets(each)}


def _brought(words: Words, places: tuple[Place, ...]) -> set[str]:
    found: tuple[Effect, ...] = ()
    for place in places:
        found += tuple(each for each in place.piece.versions[place.version] if each.do in BRINGS)
    return _named(words, found)


def _taken(words: Words, places: tuple[Place, ...]) -> set[str]:
    """Name what the civilization had by an own piece that no longer stands."""
    gone: set[str] = set()
    for place in places:
        if place.piece.key == place.own.key:
            continue
        effects = place.own.versions["normal"]
        gone |= _named(words, tuple(each for each in effects if each.do in BRINGS))
        gone |= {place.own.technology} - {""}
    return gone


def _reaches(stock: Stock, civ: str, places: tuple[Place, ...], effects: tuple[Effect, ...]) -> bool:
    """Say whether some effect works on a thing that the civilization has. `rare.json` knows who has what."""
    if any(each.do in BRINGS for each in effects):
        return True
    words, rare = Words(stock.catalogue), stock.catalogue.rare
    brought, gone = _brought(words, places), _taken(words, places)

    def has(name: str) -> bool:
        return name not in rare or name in brought or (civ in rare[name] and name not in gone)

    return any(not (named := words.targets(each)) or any(map(has, named)) for each in effects)


def _all_had(stock: Stock, places: tuple[Place, ...], effects: tuple[Effect, ...]) -> bool:
    """Say whether the others already give all of this, and more of it would be nothing."""
    new = stock.strengths(effects)
    others: dict[Key, float] = {}
    for place in places:
        for key, worth in stock.strengths(place.piece.versions[place.version]).items():
            others[key] = worth if math.isinf(worth) else others.get(key, worth)
    return all(key in others and (math.isinf(others[key]) or key[0] in _ONCE) for key in new)


def useless(stock: Stock, civ: str, places: tuple[Place, ...], piece: Piece, version: str) -> str:
    """Say why a piece gives nothing beside what stands in the other `places`, or nothing."""
    if piece.needs:
        return f"it needs the {piece.needs}, and who has that is not in our data"
    effects = piece.versions[version]
    same = next((p for p in places if p.piece.versions[p.version] == effects), None)
    if same:
        return f"it does the same as {same.piece.key}"
    if piece.slot != "unit" and not _reaches(stock, civ, places, effects):
        return f"the {civ} have nothing that it works on"
    if _all_had(stock, places, effects):
        return "the civilization has all of it already"
    return ""
