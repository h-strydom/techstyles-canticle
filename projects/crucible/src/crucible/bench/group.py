"""Puts as many versions into one match as can be read apart.

Every player has his own numbers, so the passive players of a match each take pieces too. Two versions share a player
only when they touch nothing in common. One player is the control and gets nothing.
"""

from dataclasses import dataclass

from crucible.bench.measures import WATCHED, Measure, measures, slot
from crucible.civs.load import Catalogue
from crucible.give.commands import UndeliverableError
from crucible.give.take import REMOVED, effects_of

CONTROL = 2
SUBJECTS = (1, 3, 4, 5, 6, 7, 8)  # Player 1 is the person at the game.
# Both sides of a match are one civilization. A piece of its own owner goes to the other one.
CIVILIZATIONS = ("BRITONS", "FRANKS")
# What is taken away is read in a match of its own civilization, where the control still has it.
_PARSER_NAMES = {"INCA": "INCAS", "MAYA": "MAYANS"}
# Numbers that one match reads. A guess: it keeps the script short and the file far under 1 MiB (F-0029).
MOST_LINES = 3000


@dataclass(frozen=True)
class Chosen:
    """One version of a piece that a match can try."""

    key: str
    version: str
    civilization: str
    watched: bool
    measures: tuple[Measure, ...]


@dataclass(frozen=True)
class Refused:
    """A version that no match can try yet."""

    key: str
    version: str
    why: str


@dataclass(frozen=True)
class Match:
    """One match: who gets which versions."""

    civilization: str
    watched: bool
    players: tuple[tuple[int, tuple[Chosen, ...]], ...]


def choose(catalogue: Catalogue, key: str, version: str) -> Chosen | Refused:
    """Say what a match has to read for one version, or why none can."""
    piece = catalogue.piece(key)
    try:
        found = tuple(m for effect in effects_of(piece, version) for m in measures(catalogue, effect))
    except UndeliverableError as problem:
        return Refused(key, version, str(problem))
    watched = any(each.key.kind in WATCHED for each in found)
    if watched and any(each.age for each in found):
        return Refused(key, version, "it has to be watched and starts in a later age, which is not built")
    own = _PARSER_NAMES.get(piece.civ.upper(), piece.civ.upper())
    civilization = own if version == REMOVED else next(each for each in CIVILIZATIONS if each != own)
    return Chosen(key, version, civilization, watched, found)


def _lines(chosen: list[Chosen]) -> int:
    """Give at most how many numbers these versions need: one of the player and one of the control for each."""
    return sum(2 * len(each.measures) for each in chosen)


def _filled(bins: list[list[Chosen]]) -> list[list[list[Chosen]]]:
    """Put the lists of the players into matches, as far as the players and the lines go."""
    found: list[list[list[Chosen]]] = []
    for each in bins:
        fits = (m for m in found if len(m) < len(SUBJECTS) and sum(map(_lines, m)) + _lines(each) <= MOST_LINES)
        match = next(fits, None)
        if match is None:
            found.append([each])
        else:
            match.append(each)
    return found


@dataclass
class _Bin:
    touched: set[object]
    chosen: list[Chosen]


def _bins(chosen: list[Chosen]) -> list[list[Chosen]]:
    """Give the lists of versions that one player can take, each list as full as the first fit makes it."""
    bins: list[_Bin] = []
    for each in sorted(chosen, key=lambda c: (-len(c.measures), c.key, c.version)):
        touched: set[object] = {slot(m.key) for m in each.measures}
        size = len(each.measures)
        found = next(
            (b for b in bins if b.touched.isdisjoint(touched) and _lines(b.chosen) + size * 2 <= MOST_LINES), None
        )
        if found is None:
            found = _Bin(set(), [])
            bins.append(found)
        found.touched.update(touched)
        found.chosen.append(each)
    return [b.chosen for b in bins]


def matches(chosen: list[Chosen]) -> list[Match]:
    """Group versions into matches."""
    found: list[Match] = []
    for watched in (False, True):
        others = sorted({c.civilization for c in chosen} - set(CIVILIZATIONS))
        for civilization in (*CIVILIZATIONS, *others):
            bins = _bins([c for c in chosen if c.watched == watched and c.civilization == civilization])
            for filled in _filled(bins):
                players = zip(SUBJECTS, filled, strict=False)
                found.append(Match(civilization, watched, tuple((p, tuple(b)) for p, b in players)))
    return found
