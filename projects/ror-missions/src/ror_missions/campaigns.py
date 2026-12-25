"""Finds the campaign files of an AoE1 DE installation, and takes them apart into missions."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from ror_missions.cursor import Cursor, UnreadableError

FOLDER = Path("Content", "Campaigns")
ENDING = ".aoecpn"
VERSION = b"1.10"


@dataclass(frozen=True)
class Mission:
    """The scenario file of one mission, as it stands in the campaign file."""

    campaign: str
    number: int
    title: str
    content: bytes


def _title(name: str) -> str:
    """The file calls a mission by a code, a number and its title, such as `Scn1-01-Hunting`."""
    return re.sub(r"^\w+-\d+-", "", name)


def _order(path: Path) -> tuple[int, str]:
    first = re.match(r"\d+", path.stem)
    return int(first.group()) if first else 0, path.stem


def _without_number(path: Path) -> str:
    return re.sub(r"^\d+\s+", "", path.stem)


def campaign_files(installation: Path) -> list[Path]:
    """Find the campaign files, in the order of the game."""
    folder = installation / FOLDER
    files = [path for path in folder.glob("*") if path.suffix.lower() == ENDING] if folder.is_dir() else []
    if not files:
        raise UnreadableError(f"There are no {ENDING} files in {folder}. Name the folder of the installed game.")
    return sorted(files, key=_order)


def missions_in(path: Path) -> Iterator[Mission]:
    """Give the missions of one campaign file."""
    content = path.read_bytes()
    cursor = Cursor(content)
    cursor.expect(VERSION, f"campaign of version {VERSION.decode()}")
    count = cursor.number("I")
    cursor.skip_text()
    for number in range(1, count + 1):
        size, start = cursor.numbers("Q", 2)
        title = _title(cursor.name())
        cursor.skip_text()
        if start + size > len(content):
            raise UnreadableError(f"Mission {number} stands behind the end of the file.")
        yield Mission(_without_number(path), number, title, content[start : start + size])
