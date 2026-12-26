"""Counts the texts of a made-up game folder."""

import json
from pathlib import Path

import pytest

from ror_missions.command import main
from ror_missions.mod import campaign_file
from ror_missions.wording.counts import ROME, ROME_STRINGS, SLIDES, STRINGS, marks
from ror_missions.wording.scenario import clean, fill, seats
from scenarios.library import blank, saved
from scenarios.rome import set_up

SECRET = "Words that no report may repeat"
MISSION = f"""// Sargon 1
//
81501 "A name"
81508 "1. First hint\\n2. {SECRET}"
81509 "Your scouts report:\\n\\n- one"
81510 "<BLUE>Sargon: {SECRET}"
81535 "+ Kill them."
81536 "\u2013 recovered \u2013"
"""


def test_marks_of_a_text() -> None:
    found, lines = marks("<BLUE><b>+ no</b></BLUE> <Killed P2, 1>\\n+ ō %d")
    assert lines == 2
    assert {"<BLUE>", "<b>", "variable", "line breaks", "+ lines", "U+014D", "%d or %s"} <= found


def _game(tmp_path: Path) -> Path:
    game = tmp_path / "game"
    for folder in (game / STRINGS, (game / ROME_STRINGS).parent, game / SLIDES, game / ROME / SLIDES):
        folder.mkdir(parents=True, exist_ok=True)
    _ = (game / STRINGS / "key-value-strings-utf8.txt").write_text(f'1001 "{SECRET}" // why\n', encoding="utf-8")
    _ = (game / ROME_STRINGS).write_text(MISSION, encoding="utf-8")
    shows = {"SequenceItems": [{"Data": {"Slides": [{"Duration": 9, "String": 1001}]}}]}
    text = json.dumps({"Scenarios": [{"IntroSequence": shows, "OutroSequence": shows}]})
    _ = (game / SLIDES / "cam.json").write_text(text.replace("9", "09"), encoding="utf-8")
    _ = (game / SLIDES / "broken.json").write_text("{", encoding="utf-8")
    scenario = blank()
    set_up(scenario, 72, seats(clean(), "", ""))
    fill(scenario, clean())
    path = tmp_path / "one.aoe2scenario"
    saved(scenario, path)
    content = campaign_file("Made up", [("One", path.read_bytes())], (2, 3))
    _ = (game / SLIDES / "cam.aoe2campaign").write_bytes(content)
    _ = (game / SLIDES / "bad.aoe2campaign").write_bytes(b"9.99")
    return game


def test_counts_each_place_and_prints_no_text(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["counts", str(_game(tmp_path))]) == 0
    report = capsys.readouterr().out
    assert SECRET not in report
    for line in (
        "AoE2 DE | slide before a mission: 1 texts",
        "AoE2 DE | hints: 1 texts",
        "AoE2 DE | message of a trigger:",
        "AoE2 DE | scenarios read: 1",
        "AoE2 DE | campaign files that could not be read: 1",
        "AoE2 DE | slide files that could not be read: 1",
        "Return of Rome | scouts: 1 texts",
        "Return of Rome | message with a speaker: 1 texts",
        "Return of Rome | banner: 1 texts",
    ):
        assert line in report


def test_counts_nothing_without_the_game(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["counts", str(tmp_path)]) == 2
    assert "installed AoE2 DE" in capsys.readouterr().err
