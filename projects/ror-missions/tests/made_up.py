"""Makes campaign files of our own in the form of AoE1 DE. Nothing in them comes from the game."""

import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path

PLACES = 16
SEPARATOR = struct.pack("<i", -99)
# Bytes that are no text in any form that we read, around words that may never show up.
AI = b"\xff\xfe\x00 SECRET PLAN \x9d\xff\xff\xff\x9d\xff\xff\xff \xff"
STORY = "An invented story"

type Placed = tuple[int, int, float, float]
type Wish = tuple[int, int, int, tuple[float, float, float, float], int, int, int, int]


@dataclass
class Person:
    name: str
    human: bool = False
    civilization: int = 6
    age: int = 0
    stock: tuple[int, ...] = (200, 150, 0, 100, 50)
    enemies: tuple[int, ...] = ()
    off: tuple[int, ...] = ()
    objects: list[Placed] = field(default_factory=list)
    wishes: list[Wish] = field(default_factory=list)
    with_allies: bool = False
    neutral: tuple[int, ...] = ()


@dataclass
class Invented:
    """A mission. The later fields are for files that are wrong."""

    people: list[Person]
    neutral: list[Placed] = field(default_factory=list)
    size: tuple[int, int] = (10, 8)
    version: float = 3.13
    mode: int = 4
    settings: tuple[int, ...] = (1, 0, 0, 0, 0, 0, 0)  # Conquest first, and "all conditions" last.
    ai: bytes = AI
    separator: bytes = SEPARATOR
    picture: int = 0
    owners: int = 9
    condition_places: int = 9
    after: bytes = b""
    behind: bytes = b""


def text(words: str) -> bytes:
    raw = words.encode()
    return b"\x60\x0a" + struct.pack("<H", len(raw)) + raw


def _objects(placed: list[Placed]) -> bytes:
    each = [struct.pack("<fffIHBf", x, y, 0, number, kind, 2, 0) for number, kind, x, y in placed]
    return struct.pack("<I", len(placed)) + b"".join(each)


def _head(mission: Invented, people: list[Person | None]) -> bytes:
    records = [struct.pack("<4I", 1, each.human, each.civilization, 0) if each else bytes(16) for each in people]
    return b"".join(
        [
            struct.pack("<If", 99, mission.version),
            *(text(each.name if each else "") for each in people),
            struct.pack("<16i", *[-1] * PLACES),
            *records,
            bytes(9),
            text("a file name"),
            *(text(STORY) for _ in range(5)),
            *(struct.pack("<i", 7) + text("7") for _ in range(5)),
            *(text(" <None> ") for _ in range(4)),
            struct.pack("<IiiH", mission.picture, 0, 0, 0),
        ]
    )


def _ai(mission: Invented) -> bytes:
    length = len(mission.ai)
    names = (struct.pack("<H", length) + mission.ai) * (3 * PLACES)
    return names + (struct.pack("<3I", length, 0, length) + 2 * mission.ai) * PLACES


def _stance(person: Person | None, other: int) -> int:
    if person is None:
        return 0
    return 3 if other in person.enemies else int(other in person.neutral)


def _rules(mission: Invented, people: list[Person | None]) -> bytes:
    stances = [[_stance(each, number + 1) for number in range(PLACES)] for each in people]
    switches = [[0 if each and number in each.off else 1 for number in range(20)] for each in people]
    ages = [each.age if each else 0 for each in people]
    return b"".join(
        [
            2 * mission.separator,
            struct.pack("<10i", *mission.settings, mission.mode, 900, 9000),
            *(struct.pack("<16i", *row) for row in stances),
            bytes(11520),
            SEPARATOR,
            bytes(64),
            *(struct.pack("<20i", *row) for row in switches),
            bytes(12),
            struct.pack("<16i", *ages),
            SEPARATOR,
            bytes(8),
        ]
    )


def _wishes(people: list[Person | None], places: int) -> bytes:
    parts = [struct.pack("<I", places)]
    for each in people[:8]:
        wishes = each.wishes if each else []
        parts += [
            struct.pack("<H", 3) + b"ab\0",
            bytes(12),
            bytes([bool(each and each.with_allies)]),
            struct.pack("<H", 2),
            bytes(10),
            bytes(4),
        ]
        parts.append(struct.pack("<IB", len(wishes), 0))
        parts += [
            struct.pack("<BiiffffiiiiBBB", kind, thing, player, *area, number, amount, moved, target, 0, 0, 0)
            for kind, thing, player, area, number, amount, moved, target in wishes
        ]
        parts.append(bytes(8))
    return b"".join(parts)


def mission_file(mission: Invented) -> bytes:
    people: list[Person | None] = [*mission.people, *[None] * (PLACES - len(mission.people))]
    width, height = mission.size
    tiles = bytes([0, 1, 0]) * (width * height - 4) + bytes([1, 0, 0]) * 4
    shown = people[:8]
    body = b"".join(
        [
            _head(mission, people),
            _ai(mission),
            _rules(mission, people),
            struct.pack("<II", width, height),
            tiles,
            struct.pack("<I", mission.owners),
            *(struct.pack("<5f", *(each.stock if each else (0,) * 5)) for each in shown),
            _objects(mission.neutral),
            *(_objects(each.objects if each else []) for each in shown),
            _wishes(people, mission.condition_places),
            mission.after,
        ]
    )
    packer = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    header = struct.pack("<II", 3, 0) + text("made up")
    return b"1.21" + struct.pack("<I", len(header)) + header + packer.compress(body) + packer.flush() + mission.behind


def campaign_file(missions: list[bytes]) -> bytes:
    head = b"1.10" + struct.pack("<I", len(missions)) + text("campaign")
    names = [text(f"Scn1-{number:02}-Raid No. {number}") + text("file name") for number in range(1, len(missions) + 1)]
    start = len(head) + sum(16 + len(name) for name in names)
    table = b""
    for each, name in zip(missions, names, strict=True):
        table += struct.pack("<QQ", len(each), start) + name
        start += len(each)
    return head + table + b"".join(missions)


def install(folder: Path, campaigns: dict[str, list[bytes]]) -> Path:
    """Put campaigns in a folder with the layout of an installed game."""
    inside = folder / "Content" / "Campaigns"
    inside.mkdir(parents=True)
    for name, missions in campaigns.items():
        _ = (inside / f"{name}.aoecpn").write_bytes(campaign_file(missions))
    return folder
