"""From the lines of the matches and their raw files to the printed numbers."""

import hashlib
import inspect
import json
import struct
from pathlib import Path
from typing import cast

import pytest

import matches.match as runner
from first_tests.command import main
from first_tests.evidence import STOOD_STILL, WRONG_SPEED, EvidenceError, load, middle

FOLDER = "EXP-20260101-01-test"


def record(name: str, *values: int) -> bytes:
    packed = b"".join(struct.pack("<2i", 1, value) for value in values)
    return struct.pack("<5i", 1006, 1, 1000, 1, len(name)) + name.encode() + packed + struct.pack("<i", 0)


def content(late: int) -> bytes:
    whole = record("orders", 7, 9000, 0, 0, 400) + record("gap", 33, 10)
    for number in range(1, 151):
        asked = 60_000 + 4000 * number
        whole += record("outside", number, 1, asked, asked + 100, asked + late, 51)
        whole += record("own", number, 1, asked + 2000, asked + 2066)
    return whole


@pytest.fixture
def place(tmp_path: Path) -> Path:
    folder = tmp_path / FOLDER
    folder.mkdir()
    lines: list[str] = []
    for number, (batch, result, late) in enumerate(
        [
            ("speed-2.json", "draw", 200),
            ("trial.json", "draw", 900),
            ("speed-2.json", "void", 900),
            ("speed-2.json", "draw", 200),
        ]
    ):
        name, whole = f"match-{number}", content(late)
        raw = tmp_path / "store" / FOLDER / name / f"{name}-state.xsdat"
        raw.parent.mkdir(parents=True)
        _ = raw.write_bytes(whole)
        files = {raw.name: hashlib.sha256(whole).hexdigest()}
        line: dict[str, object] = {"batch": batch, "result": result, "settings": {"speed": 2}, "notes": []}
        lines.append(json.dumps(line | {"started": "now", "files": files}))
    _ = (folder / "matches-20260101.jsonl").write_text("\n".join(lines) + "\n")
    return folder


def _call(place: Path) -> int:
    return main(["orders", str(place), "speed-2.json", "--store", str(place.parent / "store")])


def test_only_matches_that_count_are_read(place: Path, capsys: pytest.CaptureFixture[str]):
    assert _call(place) == 0
    printed = cast("dict[str, object]", json.loads(capsys.readouterr().out))
    assert printed["verdict"] == {"outcome": "pass", "why": "300 of 300 orders in time at speed 2, and 285 are needed"}
    assert [name for name in printed if name.startswith("match-")] == ["match-0", "match-3"]
    assert printed["speed for tests"] == 2


def test_a_changed_or_cut_or_lost_file_stops_the_reading(place: Path, capsys: pytest.CaptureFixture[str]):
    raw = place.parent / "store" / FOLDER / "match-0/match-0-state.xsdat"
    whole = raw.read_bytes()
    _ = raw.write_bytes(whole + record("own", 1, 1, 1, 1))
    assert _call(place) == 2
    assert "RUN-8" in capsys.readouterr().err
    _ = raw.write_bytes(whole[:-3])
    lines = place / "matches-20260101.jsonl"
    before, after = (hashlib.sha256(each).hexdigest() for each in (whole, whole[:-3]))
    first, *others = lines.read_text().splitlines()
    _ = lines.write_text("\n".join([first.replace(before, after), *others]))
    assert _call(place) == 2
    assert "is cut" in capsys.readouterr().err
    raw.unlink()
    with pytest.raises(EvidenceError, match="lost its raw file"):
        _ = load(place, place.parent / "store" / FOLDER, ["speed-2.json"])


def test_the_output_of_the_program_outside_goes_with_its_match(place: Path):
    output = place.parent / "output.json"
    _ = output.write_text('{"states": 9, "answered": {"7": 150}}\n')
    first, _second = load(place, place.parent / "store" / FOLDER, ["speed-2.json"], [output])
    assert first.answered == {7: 150}


def test_the_runner_still_writes_the_notes_that_are_looked_for():
    source = inspect.getsource(runner)
    assert WRONG_SPEED in source
    assert STOOD_STILL in source


def test_the_middle_is_one_of_the_values():
    assert (middle([3, 1, 2]), middle([4, 1, 2, 3]), middle(range(100), 0.95)) == (2, 3, 95)
    with pytest.raises(EvidenceError):
        _ = middle([])


@pytest.mark.parametrize("batch", ["speed-2.json", "a-batch-that-nobody-names.json"])
def test_a_match_with_orders_of_the_computer_players_leaves_it_undecided(
    place: Path, capsys: pytest.CaptureFixture[str], batch: str
):
    """However many quiet matches came after it."""
    file = place / "matches-20260101.jsonl"
    line = {"batch": batch, "result": "void", "ended": "computer orders", "started": "now", "computer_orders": 1}
    _ = file.write_text(json.dumps(line) + "\n" + file.read_text())
    assert _call(place) == 0
    printed = cast("dict[str, dict[str, str]]", json.loads(capsys.readouterr().out))
    assert printed["verdict"]["outcome"] == "undecided"
    assert "computer players" in printed["verdict"]["why"]
    assert "without deciding" not in printed
