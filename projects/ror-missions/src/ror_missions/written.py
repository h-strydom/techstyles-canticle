"""Reads the map, the objects and the players of a scenario of Return of Rome, to compare it with its original.

It does not use the library that writes our scenarios, so that a mistake of the library shows. It steps over every AI
and every text by its length (standards/opponents.md, OPP-2), and stops before the triggers.
"""

import zlib
from dataclasses import dataclass
from pathlib import Path

from ror_missions.cursor import Cursor, UnreadableError

VERSION = b"1.59"
PLACES = 16
SEATS = 8
SEPARATOR = b"\x9d\xff\xff\xff"
LARGEST = 64 * 2**20
LARGEST_MAP = 480
FIRST_AGE = 2
PLAYER_VERSION = 2.1
COLOURS = ("blue", "red", "green", "yellow", "cyan", "purple", "grey", "orange")


@dataclass(frozen=True)
class Placed:
    """An object as the file holds it."""

    owner: int
    kind: int
    x: float
    y: float
    z: float
    rotation: float
    state: int = 2
    inside: int = -1  # The number of the object that it stands in.


@dataclass(frozen=True)
class Taker:
    """A player who takes part."""

    name: str
    human: bool
    civilization: str
    buildings_of: str  # The civilization whose buildings he has.
    age: int
    stock: tuple[int, ...]  # Food, wood, gold and stone.
    population: int
    stances: tuple[int, ...]
    without_units: tuple[int, ...]
    without_buildings: tuple[int, ...]
    without_technologies: tuple[int, ...]
    colour: str = ""
    wins_with_allies: bool = False


@dataclass(frozen=True)
class Written:
    """What a scenario holds, as far as the original has it too."""

    size: int
    terrain: bytes
    heights: bytes
    players: tuple[Taker, ...]
    objects: tuple[Placed, ...]
    layers: bytes  # Two bytes for each tile: a second terrain on top, or -1.
    victory: tuple[int, ...]
    triggers: int


@dataclass
class _Start:
    names: list[str]
    active: list[bool]
    human: list[bool]
    civilizations: list[str]
    buildings_of: list[str]


@dataclass
class _Limits:
    technologies: list[tuple[int, ...]]
    units: list[tuple[int, ...]]
    buildings: list[tuple[int, ...]]
    ages: tuple[int, ...]
    triggers: int


def _unpacked(content: bytes) -> bytes:
    head = Cursor(content)
    head.expect(VERSION, f"scenario of version {VERSION.decode()}")
    head.skip(4 + 4 + 4)  # The length of the head is 0 in the files of the library.
    head.skip(head.number("I"))
    head.skip(4 + 4 + 4)
    head.skip(4 * head.number("I"))
    head.skip(head.number("I"))
    head.skip(4)
    unpacker = zlib.decompressobj(-zlib.MAX_WBITS)
    try:
        found = unpacker.decompress(content[head.place :], LARGEST)
    except zlib.error as problem:
        raise UnreadableError("The packed part is damaged.") from problem
    if not unpacker.eof:
        raise UnreadableError("The packed part ends too early, or is too large.")
    return found


def _start(cursor: Cursor) -> _Start:
    cursor.skip(4 + 4 + 4 + 4)
    names = [cursor.take(256).split(b"\0")[0].decode(errors="replace") for _ in range(PLACES)]
    cursor.skip(4 * PLACES)
    start = _Start(names, [], [], [], [])
    for _ in range(PLACES):
        start.active.append(bool(cursor.number("I")))
        start.human.append(bool(cursor.number("I")))
        start.civilizations.append(cursor.name())
        start.buildings_of.append(cursor.name())
        cursor.skip(4)
    cursor.skip(4 * PLACES + 4 * PLACES + 9)
    cursor.skip_short()
    return start


def _skip_texts_and_ai(cursor: Cursor) -> None:
    cursor.skip(6 * 4)
    for _ in range(6 + 3 + 1):  # Messages, scenes, and the name of a picture.
        cursor.skip_short()
    _, width, height = cursor.numbers("I", 3)
    if width * height:
        raise UnreadableError("The scenario holds a picture, and we do not know its form.")
    cursor.skip(2)
    for _ in range(2 * PLACES + PLACES):  # Old texts, and the names of the AIs.
        cursor.skip_short()
    for _ in range(PLACES):
        cursor.skip(8)
        cursor.skip(cursor.number("I"))
    cursor.skip(PLACES)
    cursor.expect(SEPARATOR, "separator after the AIs")


def _forbidden(cursor: Cursor) -> list[tuple[int, ...]]:
    counts = cursor.numbers("I", PLACES)
    return [cursor.numbers("I", count) for count in counts]


def _limits(cursor: Cursor) -> _Limits:
    technologies = _forbidden(cursor)
    units = _forbidden(cursor)
    buildings = _forbidden(cursor)
    cursor.skip(3 * 4)
    ages = cursor.numbers("I", PLACES)
    cursor.skip(12 + 4 + 1 + 8 + 7)
    return _Limits(technologies, units, buildings, ages, cursor.number("I"))


def _map(cursor: Cursor) -> tuple[tuple[int, ...], int, bytes]:
    for _ in range(3):
        cursor.skip_text()
    cursor.skip(2 + 8 * PLACES + 1)
    populations = cursor.numbers("I", PLACES)
    cursor.skip(4 + 4 + 4 + 1)
    width, height = cursor.numbers("i", 2)
    if width != height or not 0 < width <= LARGEST_MAP:
        raise UnreadableError(f"The map would be {width} by {height}.")
    return populations, width, cursor.take(7 * width * height)


def _stocks(cursor: Cursor) -> list[tuple[int, ...]]:
    found: list[tuple[int, ...]] = []
    for _ in range(PLACES):
        gold, wood, food, stone = cursor.numbers("i", 4)
        cursor.skip(3 * 4)
        found.append((food, wood, gold, stone))
    return found


def _colours_and_allies(cursor: Cursor) -> list[tuple[str, bool]]:
    found: list[tuple[str, bool]] = []
    cursor.skip(SEATS * 7 * 4 + 4)
    for _ in range(SEATS):
        cursor.skip_short()
        cursor.skip(4 + 4 + 2 + 2)
        with_allies = bool(cursor.number("B"))
        others = cursor.number("H")
        cursor.skip(others + 4 * others)
        found.append((COLOURS[cursor.number("I") % len(COLOURS)], with_allies))
        (version,) = cursor.fractions(1)
        if round(version, 1) != PLAYER_VERSION:
            raise UnreadableError("The part about the players has a form that we do not know.")
        old_parts = cursor.number("H")
        cursor.skip(7 + 44 * old_parts)
        parts = cursor.number("B")
        cursor.skip(7 + 32 * parts + 4)
    return found


def _objects(cursor: Cursor, owners: int) -> tuple[Placed, ...]:
    found: list[Placed] = []
    for owner in range(owners):
        for _ in range(cursor.number("I")):
            x, y, z = cursor.fractions(3)
            cursor.skip(4)
            kind = cursor.number("H")
            state = cursor.number("B")
            (rotation,) = cursor.fractions(1)
            cursor.skip(2)
            inside = cursor.number("i")
            cursor.skip(1 + 4)
            cursor.skip(cursor.number("I"))
            found.append(Placed(owner, kind, x, y, z, rotation, state, inside))
    return tuple(found)


def read_written(path: Path) -> Written:
    """Read a scenario of Return of Rome.

    Raises:
        UnreadableError: the file is damaged, or has a form that we do not know.
    """
    cursor = Cursor(_unpacked(path.read_bytes()))
    start = _start(cursor)
    _skip_texts_and_ai(cursor)
    stocks = _stocks(cursor)
    cursor.expect(SEPARATOR, "separator before the victory")
    victory = cursor.numbers("i", 10)
    stances = [cursor.numbers("I", PLACES) for _ in range(PLACES)]
    cursor.skip(11520)
    cursor.expect(SEPARATOR, "separator after the stances")
    cursor.skip(4 * PLACES + 4)
    limits = _limits(cursor)
    populations, size, tiles = _map(cursor)
    owners = cursor.number("I")
    looks = _colours_and_allies(cursor)
    active = [place for place in range(PLACES) if start.active[place]]
    return Written(
        size=size,
        terrain=tiles[::7],
        heights=tiles[1::7],
        players=tuple(
            Taker(
                name=start.names[place],
                human=start.human[place],
                civilization=start.civilizations[place],
                buildings_of=start.buildings_of[place],
                age=limits.ages[place] - FIRST_AGE,
                stock=stocks[place],
                population=populations[place],
                stances=stances[place],
                without_units=limits.units[place],
                without_buildings=limits.buildings[place],
                without_technologies=limits.technologies[place],
                colour=looks[place][0],
                wins_with_allies=looks[place][1],
            )
            for place in active
        ),
        objects=_objects(cursor, owners),
        layers=b"".join(tiles[place : place + 2] for place in range(5, len(tiles), 7)),
        victory=victory,
        triggers=limits.triggers,
    )
