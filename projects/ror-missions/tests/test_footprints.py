"""Reads data files of our own. The real ones belong to the games."""

import json
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import pytest

from ror_missions import footprints
from ror_missions.cursor import TEXT_MARK, UnreadableError

RULES, TERRAINS = 8, 40


@dataclass
class Thing:
    type: int
    collision_size_x: float
    collision_size_y: float
    obstruction_type: int = 2


@dataclass
class Owner:
    units: list[Thing | None]


@dataclass
class Rule:
    passable_buildable_dmg_multiplier: list[float]


@dataclass
class Data:
    civs: list[Owner]
    terrain_restrictions: list[Rule]


def _text(words: str) -> bytes:
    return TEXT_MARK + struct.pack("<H", len(words)) + words.encode()


def _object(number: int, kind: int, size: tuple[float, float, float]) -> bytes:
    front = struct.pack("<B 7h B h f B 3f", kind, number, 5001, 0, 14, 0, 0, 0, 0, 1, 2.0, 0, *size)
    return front + bytes(40) + _text(f"Thing {number}") + struct.pack("<h", number)


def _original(folder: Path, *objects: bytes) -> Path:
    """Ground 0 carries feet and ground 1 ships."""
    rules = b""
    for rule in range(RULES):
        carries = {7: 0, 3: 1}.get(rule)
        rules += struct.pack(f"<{TERRAINS}f", *(float(kind == carries) for kind in range(TERRAINS)))
        rules += b"\xff" * 16 * TERRAINS
    # A picture with the number of an object stands before the first owner, and must not be taken for one.
    content = b"VER 4.5\0" + struct.pack("<HH", RULES, TERRAINS) + bytes(4 * RULES) + rules
    content += _text("A picture") + bytes(60) + _text("Gaia") + b"".join(objects)
    packer = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    (folder / "Data").mkdir(parents=True)
    _ = (folder / "Data" / "empires.dat").write_bytes(packer.compress(content) + packer.flush())
    return folder


@pytest.fixture(autouse=True)
def _small_table(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(footprints, "kinds", lambda: [0, 50, 365, 80])
    monkeypatch.setattr(footprints, "terrains", lambda: [0, 1])
    units: list[Thing | None] = [None] * 1200
    units[103], units[50], units[411] = Thing(80, 1.5, 1.5), Thing(80, 1.5, 1.5, 0), Thing(10, 0.5, 0.5)
    ground = [Rule([0.0] * 200) for _ in range(14)]
    ground[7].passable_buildable_dmg_multiplier[0] = ground[13].passable_buildable_dmg_multiplier[1] = 1.0
    data = Data([Owner(units), Owner([None] * 1200)], ground)

    def read_data(_path: Path) -> Data:
        return data

    monkeypatch.setattr(footprints, "read_data", read_data)
    monkeypatch.setattr(footprints, "new_object", {0: 103, 50: 50, 365: 411}.__getitem__)


ACADEMY, FARM = _object(0, 80, (1.5, 1.5, 3.0)), _object(50, 80, (1.5, 1.5, 0.0))
OAK, SHALLOWS = _object(365, 10, (0.5, 0.5, 2.0)), _object(80, 10, (0.0, 0.0, 0.0))


def test_reads_the_ground_and_what_fills_a_tile(tmp_path: Path) -> None:
    text = footprints.footprints(_original(tmp_path, ACADEMY, FARM, OAK, SHALLOWS), tmp_path)
    assert cast("object", json.loads(text)) == {
        "original": {"foot": [0], "ship": [1], "blocks": {"0": [1.5, 1.5], "365": [0.5, 0.5]}},
        "rome": {"foot": [0], "ship": [1], "blocks": {"103": [1.5, 1.5], "411": [0.5, 0.5]}},
    }


def test_says_which_object_is_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(UnreadableError, match="no object 365"):
        _ = footprints.footprints(_original(tmp_path / "a", ACADEMY, FARM, SHALLOWS), tmp_path)
    monkeypatch.setattr(footprints, "new_object", dict.fromkeys((0, 50, 365), 7).__getitem__)
    with pytest.raises(UnreadableError, match="Return of Rome has no object 7"):
        _ = footprints.footprints(_original(tmp_path / "b", ACADEMY, FARM, OAK, SHALLOWS), tmp_path)
