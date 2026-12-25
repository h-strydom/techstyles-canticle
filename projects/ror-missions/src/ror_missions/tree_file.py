"""Reads the technology tree out of the data file of AoE1 DE, `Data/empires.dat`.

The file is one packed block. Near its front stand the effects of all technologies, and at its very end the
technologies themselves. The parts between them (units, civilizations) have a form that we do not need, so the reader
looks for the two places where a whole list can be read without one wrong mark. Names come from the game's own list of
texts, because the data file calls some technologies by an older name.
"""

import re
import struct
import zlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ror_missions.cursor import TEXT_MARK, UnreadableError
from ror_missions.names import civilization_name, object_name

DATA = Path("Data", "empires.dat")
TEXTS = Path("Data", "Localization", "en", "strings.txt")
SMALLEST_LIST, LARGEST_LIST = 100, 400
LARGEST_DATA = 64 * 2**20  # Bytes, unpacked. The file of 2026 has less than two million.

# 4 technologies that it needs, 3 costs, how many of the 4 are enough, where it is researched, name, text, time,
# effect, kind, picture, button, 3 numbers for help. Its name follows.
TECHNOLOGY = struct.Struct("<4h hhBhhBhhB hhHHhhhhb3i")
NEEDED, PLACE, NAME, EFFECT = 13, 14, 15, 18
COMMAND = struct.Struct("<Bhhhf")
GIVE, UPGRADE, SWITCH_OFF = 2, 3, 102

# These technologies have no name in the texts: they are done by themselves when the building stands, or its age comes.
STANDS = {
    **{0: "Dock", 10: "Granary", 17: "Temple", 26: "Market", 33: "Government Center", 39: "Storage Pit"},
    **{53: "Siege Workshop", 55: "Archery Range", 62: "Barracks", 67: "Stable", 72: "Academy"},
}
# The data file does not say in the technology where these are trained. The game's texts and its buildings do.
TRAINED = {64: "Barracks", 123: "Barracks", 124: "Stable", 118: "Dock"}
# The names of two civilizations in the list of effects are not those of the people.
PEOPLES = {"Carthage": "Carthaginian", "Palmyra": "Palmyran"}


@dataclass(frozen=True)
class Step:
    """A technology of the game: something that a player researches, or that happens by itself."""

    name: str
    needs: tuple[int, ...]
    enough: int
    place: str
    stands: str
    gives: tuple[str, ...]


@dataclass(frozen=True)
class TreeOfTheGame:
    steps: dict[int, Step]
    lacking: dict[str, tuple[int, ...]]


type _Command = tuple[int, int, int, int, float]


def _name(content: bytes, place: int) -> tuple[str, int] | None:
    start = place + 4
    if content[place : place + 2] != TEXT_MARK:
        return None
    end = start + int.from_bytes(content[place + 2 : start], "little")
    return (content[start:end].decode("latin-1"), end) if end <= len(content) else None


def _technologies(content: bytes, place: int) -> list[tuple[int, ...]] | None:
    """Read the list of technologies, if one starts here and fills the file to its end."""
    count = int.from_bytes(content[place : place + 2], "little")
    if not SMALLEST_LIST <= count <= LARGEST_LIST:
        return None
    place += 2
    found: list[tuple[int, ...]] = []
    for _ in range(count):
        name = _name(content, place + TECHNOLOGY.size)
        if name is None:
            return None
        found.append(TECHNOLOGY.unpack_from(content, place))
        place = name[1]
    return found if place == len(content) else None


def _effects(content: bytes, place: int) -> list[tuple[str, list[_Command]]] | None:
    """Read the list of effects, if one starts here."""
    count = int.from_bytes(content[place : place + 4], "little")
    if not SMALLEST_LIST <= count <= LARGEST_LIST:
        return None
    place += 4
    found: list[tuple[str, list[_Command]]] = []
    for _ in range(count):
        name = _name(content, place)
        if name is None:
            return None
        start = name[1] + 2
        place = start + COMMAND.size * int.from_bytes(content[name[1] : start], "little")
        if place > len(content):
            return None
        found.append((name[0], list(COMMAND.iter_unpack(content[start:place]))))
    return found


def _find[T](content: bytes, read: Callable[[bytes, int], list[T] | None], before: int, what: str) -> list[T]:
    """Try each place in front of a text. The list starts `before` bytes ahead of its first name."""
    place = content.find(TEXT_MARK)
    while place >= 0:
        found = read(content, place - before) if place >= before else None
        if found is not None:
            return found
        place = content.find(TEXT_MARK, place + 1)
    raise UnreadableError(f"The data file has no list of {what} in a form that we know.")


def _unpacked(path: Path) -> bytes:
    unpacker = zlib.decompressobj(-zlib.MAX_WBITS)
    try:
        return unpacker.decompress(path.read_bytes(), LARGEST_DATA)
    except zlib.error as problem:
        raise UnreadableError(f"{path.name} is damaged.") from problem


def _texts(path: Path) -> dict[int, str]:
    lines = re.finditer(r'^(\d+)\s*,\s*"([^"]*)"', path.read_text(encoding="utf-8-sig"), re.MULTILINE)
    return {int(line[1]): line[2] for line in lines}


def _gives(commands: list[_Command]) -> tuple[str, ...]:
    given = [kind for what, kind, on, _, _ in commands if what == GIVE and on == 1]
    better = [to for what, kind, to, _, _ in commands if what == UPGRADE and object_name(kind) != object_name(to)]
    names = dict.fromkeys(object_name(kind) for kind in given + better)
    return tuple(name for name in names if not name.startswith("object "))


def read_tree(installation: Path) -> TreeOfTheGame:
    """Read the steps of the tree, and what each civilization lacks.

    Raises:
        UnreadableError: the data file is damaged, or has a form that we do not know.
    """
    content = _unpacked(installation / DATA)
    texts = _texts(installation / TEXTS)
    technologies = _find(content, _technologies, 2 + TECHNOLOGY.size, "technologies")
    effects = _find(content, _effects, 4, "effects")
    steps: dict[int, Step] = {}
    for number, values in enumerate(technologies):
        gives = _gives(effects[values[EFFECT]][1]) if 0 <= values[EFFECT] < len(effects) else ()
        name = texts.get(values[NAME], "") if values[PLACE] >= 0 else ""
        needs = tuple(each for each in values[:4] if each >= 0)
        if name or number in STANDS or (gives and values[PLACE] < 0):
            place = object_name(values[PLACE]) if values[PLACE] >= 0 else TRAINED.get(number, "")
            steps[number] = Step(name, needs, values[NEEDED], place, STANDS.get(number, ""), gives)
    needed = {each for step in steps.values() for each in step.needs} - set(steps)
    for number in needed:
        values = technologies[number]
        needs = tuple(each for each in values[:4] if each >= 0)
        steps[number] = Step("", needs, values[NEEDED], "", "", ())
    lacking: dict[str, tuple[int, ...]] = {}
    for title, commands in effects:
        people, tree, _ = title.partition(" Tech. Tree")
        if tree:
            off = {int(number) for what, _, _, _, number in commands if what == SWITCH_OFF}
            lacking[PEOPLES.get(people, people)] = tuple(sorted(off & set(steps)))
    unknown = {civilization_name(number) for number in range(1, 17)} - set(lacking)
    if unknown:
        raise UnreadableError(f"The data file has no tree for: {', '.join(sorted(unknown))}.")
    return TreeOfTheGame(dict(sorted(steps.items())), dict(sorted(lacking.items())))
