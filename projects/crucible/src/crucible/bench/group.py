"""Puts as many versions into one match as can be read apart.

Every player has his own numbers, so the passive players of a match each take pieces too. Two versions share a player
only when they touch nothing in common. A control gets nothing, and each civilization of a match has one.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from crucible.bench.measures import COUNT, HEALED, WATCHED, Measure, measures, slot
from crucible.civs.load import Catalogue
from crucible.give.commands import UndeliverableError
from crucible.give.take import REMOVED, effects_of

CONTROL = 2
# A piece is tried against a control of the same civilization. A piece of its own owner takes the other one.
CIVILIZATIONS = ("BRITONS", "FRANKS")
# What is taken away is read in a match of its own civilization, where the control still has it.
_PARSER_NAMES = {"INCA": "INCAS", "MAYA": "MAYANS"}
PLAYERS = 8
SHIFTED = "shifted"  # Given, and a wrong number is expected.
WITHHELD = "withheld"  # Planned and read as usual, and not given.
# Numbers that one match reads. 631 were seen to load and run. The file takes 60 bytes for each, and a script stops
# writing at 1 MiB (F-0029), near 17,000. How long a script the game loads is not known.
MOST_LINES = 6000
FIRST_LINES = 1500  # The first match holds what matters most, so it stays nearer to what was seen.
# A healing match makes a unit for each number that it watches, and a player's square has room for so many.
MOST_HURT = 80


@dataclass(frozen=True)
class Chosen:
    """One version of a piece that a match can try."""

    key: str
    version: str
    civilization: str
    watched: bool
    measures: tuple[Measure, ...]
    trap: str = ""  # SHIFTED or WITHHELD: it has to come out wrong, to see that this match can say no.


@dataclass(frozen=True)
class Refused:
    """A version that no match can try yet."""

    key: str
    version: str
    why: str


@dataclass(frozen=True)
class Match:
    """One match: who gets which versions."""

    civilization: str  # Of the first control.
    watched: bool
    players: tuple[tuple[int, tuple[Chosen, ...]], ...]  # Those with pieces.
    civilizations: tuple[tuple[int, str], ...] = ()  # Of every player.
    controls: tuple[tuple[int, int], ...] = ()  # Who has which control.


def choose(catalogue: Catalogue, key: str, version: str) -> Chosen | Refused:
    """Say what a match has to read for one version, or why none can."""
    piece = catalogue.piece(key)
    try:
        effects = effects_of(piece, version)
        # That a unit is available says nothing about whether it can be trained, as seen in the game. An earlier
        # match is judged as it was played all the same.
        if not catalogue.then and any(effect.do == "train" for effect in effects):
            return Refused(key, version, "a unit to train is tried in a castle match")
        found = tuple(m for effect in effects for m in measures(catalogue, effect))
    except UndeliverableError as problem:
        return Refused(key, version, str(problem))
    watched = any(each.key.kind in WATCHED for each in found)
    if any(each.age and each.key.kind == COUNT for each in found):
        return Refused(key, version, "a gift that comes with a later age cannot be seen to wait for it")
    own = _PARSER_NAMES.get(piece.civ.upper(), piece.civ.upper())
    civilization = own if version == REMOVED else next(each for each in CIVILIZATIONS if each != own)
    return Chosen(key, version, civilization, watched, found)


def _lines(chosen: list[Chosen]) -> int:
    """Give at most how many numbers these versions need: one of the player and one of the control for each."""
    return sum(2 * len(each.measures) for each in chosen)


def _hurt(chosen: list[Chosen]) -> int:
    return sum(m.key.kind == HEALED for each in chosen for m in each.measures)


@dataclass
class _Bin:
    touched: set[object]
    chosen: list[Chosen]
    cap: int = MOST_LINES

    def takes(self, each: Chosen) -> bool:
        both = [*self.chosen, each]
        free = self.touched.isdisjoint(slot(m.key) for m in each.measures)
        return free and _lines(both) <= self.cap and _hurt(both) <= MOST_HURT

    def put(self, each: Chosen) -> None:
        self.touched.update(slot(m.key) for m in each.measures)
        self.chosen.append(each)


type Rank = Callable[[Chosen], int]


def _bins(chosen: list[Chosen], rank: Rank, spare: int) -> list[list[Chosen]]:
    """Give the lists of versions that one player can take, each list as full as the first fit makes it."""
    bins: list[_Bin] = []
    for each in sorted(chosen, key=lambda c: (rank(c), -len(c.measures), c.key, c.version)):
        found = next((b for b in bins if b.takes(each)), None)
        if found is None:
            found = _Bin(set(), [], FIRST_LINES if rank(each) == 0 else MOST_LINES - spare)
            bins.append(found)
        found.put(each)
    return [b.chosen for b in bins]


@dataclass
class _Open:
    """A match that still takes players."""

    watched: bool
    cap: int
    players: list[tuple[str, list[Chosen]]]

    def takes(self, civilization: str, chosen: list[Chosen]) -> bool:
        civilizations = {civ for civ, _ in self.players} | {civilization}
        lines = sum(_lines(each) for _, each in self.players) + _lines(chosen)
        return len(self.players) + 1 + len(civilizations) <= PLAYERS and lines <= self.cap


def _filled(chosen: list[Chosen], rank: Rank, spare: int) -> list[_Open]:
    found: list[_Open] = []
    for watched in (False, True):
        lists = [
            (civ, each)
            for civ in sorted({c.civilization for c in chosen})
            for each in _bins([c for c in chosen if c.watched == watched and c.civilization == civ], rank, spare)
        ]
        for civ, each in sorted(
            lists, key=lambda pair: (min(map(rank, pair[1])), pair[0] not in CIVILIZATIONS, pair[0])
        ):
            match = next((m for m in found if m.watched == watched and m.takes(civ, each)), None)
            if match is None:
                first = min(map(rank, each)) == 0
                match = _Open(watched, (FIRST_LINES if first else MOST_LINES) - spare, [])
                found.append(match)
            match.players.append((civ, each))
    # What was asked for comes first, also where it has to be watched.
    return sorted(found, key=lambda m: min(rank(c) for _, chosen in m.players for c in chosen))


def _set_trap(match: _Open, traps: Sequence[Chosen], kind: str) -> None:
    """Plan a version once more for one player of the match, as a trap."""
    for trap in traps:
        owner = trap.key.split("/")[0].upper()
        for civ, chosen in match.players:
            if civ != owner and all(_Bin({slot(m.key) for m in c.measures}, []).takes(trap) for c in chosen):
                chosen.append(replace(trap, trap=kind, civilization=civ))
                return
    for trap in traps:  # Else a player for it alone, if a seat is left.
        owner = trap.key.split("/")[0].upper()
        civilizations = {civ for civ, _ in match.players}
        for civ in (*sorted(civilizations), *CIVILIZATIONS):
            if civ != owner and len(match.players) + 1 + len(civilizations | {civ}) <= PLAYERS:
                match.players.append((civ, [replace(trap, trap=kind, civilization=civ)]))
                return
    raise ValueError("No player of a match has room for a trap.")


def _seated(match: _Open) -> Match:
    """Number the players. The first control is player 2, as player 1 is the person at the game."""
    free = [number for number in range(1, PLAYERS + 1) if number != CONTROL]
    controls: dict[str, int] = {}
    players: list[tuple[int, tuple[Chosen, ...]]] = []
    civilizations: dict[int, str] = {}
    mine: list[tuple[int, int]] = []
    for civ, chosen in sorted(match.players, key=lambda pair: pair[0] != match.players[0][0]):
        if civ not in controls:
            controls[civ] = free.pop(0) if controls else CONTROL
            civilizations[controls[civ]] = civ
        number = free.pop(0)
        civilizations[number] = civ
        players.append((number, tuple(chosen)))
        mine.append((number, controls[civ]))
    return Match(
        match.players[0][0],
        match.watched,
        tuple(players),
        tuple(sorted(civilizations.items())),
        tuple(mine),
    )


def _none(_: Chosen) -> int:
    return 0


def matches(chosen: list[Chosen], rank: Rank = _none, traps: Sequence[Chosen] = ()) -> list[Match]:
    """Group versions into matches. A lower rank comes in an earlier match. `traps` are tried one after the other."""
    spare = 2 * max((_lines([each]) for each in traps), default=0)
    found = _filled(chosen, rank, spare)
    if traps:
        for match in found:
            _set_trap(match, traps, SHIFTED)
            _set_trap(match, traps, WITHHELD)
    return [_seated(match) for match in found]


def together(chosen: list[Chosen], traps: Sequence[Chosen] = ()) -> list[Match]:
    """Group versions so that all of one key stand in the same match, in the order of the keys as they come.

    An item is offered only with a proof for every rarity, so one match then offers all that it holds. A key that is
    watched and read takes one match of each kind. One that is too big for one match takes several of its own.
    """

    def made(group: list[Chosen]) -> list[Match]:
        return matches(group, lambda _: 1, traps)

    def fits(group: list[Chosen]) -> bool:
        found = made(group)
        return len(found) == len({each.watched for each in found})

    groups: list[list[Chosen]] = []
    for key in dict.fromkeys(each.key for each in chosen):
        own = [each for each in chosen if each.key == key]
        found = next((group for group in groups if fits([*group, *own])), None)
        if found is None:
            groups.append(own)
        else:
            found.extend(own)
    return [each for group in groups for each in made(group)]
