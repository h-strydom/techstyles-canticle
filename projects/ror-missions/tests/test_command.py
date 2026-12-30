import hashlib
from pathlib import Path

import pytest
from made_up import STORY, Invented, install, mission_file

from ror_missions.command import main


def test_prints_the_facts_of_a_mission(installation: Path, raid: Invented, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["facts", "--from", str(installation), "the raids", "1"]) == 0
    digest = hashlib.sha256(mission_file(raid)).hexdigest()
    expected = f"""\
The Raids, mission 1
SHA-256: {digest}
Map: 10 x 8. grass 95%, water 5%
Victory: mode custom, conquest

Player 1, Tribe: human, Hittite, Stone Age
  200 food, 150 wood, 0 gold, 100 stone, population limit 50
  Switched off: Iron Age, Wonder
  Sees: player 2 enemy
  To win: bring to an area, move the War Chest of player 2 at (6, 6), area (1, 2) to (3, 4)
  To win: defeat a player, player 2
  1 Priest: (1, 2)

Player 2, Ōkuni: computer, Babylonian, Bronze Age
  200 food, 150 wood, 0 gold, 100 stone, population limit 50
  Sees: player 1 enemy
  To win: destroy, target the Priest of player 1 at (1, 2), player 1
  To win: have, number 3, amount 2000
  9 Medium Wall: from (0, 7) to (8, 7)
  1 War Chest: (6, 6)

Nobody's
  1 Berry Bush: (4, 4)
  1 objects of 1 kinds without a name here, such as trees
"""
    assert capsys.readouterr().out == expected


def test_never_prints_the_ai_or_a_story(installation: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["facts", "--from", str(installation), "the raids", "1"]) == 0
    assert main(["list", "--from", str(installation)]) == 0
    shown = capsys.readouterr()
    assert "SECRET" not in shown.out + shown.err
    assert STORY not in shown.out + shown.err


def test_shows_numbers_without_a_name(installation: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["facts", "--from", str(installation), "late", "1"]) == 0
    shown = capsys.readouterr().out
    assert "civilization 99" in shown
    assert "1 object 9999: (2, 2)" in shown


def test_lists_every_mission(installation: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list", "--from", str(installation)]) == 0
    first, _, third, last = capsys.readouterr().out.splitlines()
    assert first.startswith("The Raids 1: 10 x 8, 1 computer players, ")
    assert third.startswith("The Late Raids 1: 10 x 8, 0 computer players, ")
    assert last == "3 missions without a problem, 0 problems"


def test_one_bad_mission_does_not_stop_the_list(
    raid: Invented, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    good = mission_file(raid)
    folder = install(tmp_path / "game", {"1 Mixed": [good[:60], good]})
    assert main(["list", "--from", str(folder)]) == 2
    shown = capsys.readouterr()
    assert "Mixed 1: " in shown.err
    assert "1 missions without a problem, 1 problems" in shown.out


def test_says_what_is_missing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list", "--from", str(tmp_path)]) == 2
    assert "no .aoecpn files" in capsys.readouterr().err


def test_one_cut_file_does_not_stop_the_list(installation: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cut = installation / "Content" / "Campaigns" / "2 The Raids.aoecpn"
    _ = cut.write_bytes(cut.read_bytes()[:-10])
    (installation / "Content" / "Campaigns" / "3 No File.aoecpn").mkdir()
    assert main(["list", "--from", str(installation)]) == 2
    shown = capsys.readouterr()
    assert "The Late Raids 1: " in shown.out
    assert "2 missions without a problem, 2 problems" in shown.out
    assert [line.partition(":")[0] for line in shown.err.splitlines()] == ["2 The Raids.aoecpn", "3 No File.aoecpn"]


def test_a_file_or_folder_that_does_not_open_gives_one_line(
    installation: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (installation / "Content" / "Campaigns" / "3 No File.aoecpn").mkdir()
    no_folder = tmp_path / "file"
    no_folder.touch()
    for arguments in (["facts", "--from", str(installation), "no file", "1"], ["suite", str(no_folder)]):
        assert main(arguments) == 2
        assert len(capsys.readouterr().err.splitlines()) == 1


def test_converts_and_compares(raid: Invented, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    raid.neutral = raid.neutral[:1]
    raid.size = (10, 10)
    game = install(tmp_path / "square", {"1 The Raids": [mission_file(raid)], "2 Others": [b"no mission"]})
    out = tmp_path / "out"
    assert main(["convert", "--campaign", "raids", "--from", str(game), str(out)]) == 0
    assert "The Raids 1: 100 tiles, 12 objects kept, 0 exceptions" in capsys.readouterr().out
    assert "comfort: player 1 has a population limit of 200, and not 50" in (
        out / "the-raids-1.differences.txt"
    ).read_text(encoding="utf-8")
    assert main(["compare", "--campaign", "raids", "--original", "--from", str(game), str(out)]) == 2
    _ = capsys.readouterr()  # The line shows the first difference only, and the file all of them.
    assert "the population limit is not the original's" in (out / "the-raids-1.differences.txt").read_text(
        encoding="utf-8"
    )
    assert main(["compare", "--campaign", "raids", "--from", str(game), str(out)]) == 0
    assert main(["convert", "--from", str(game), str(out)]) == 2
    assert main(["convert", "--campaign", "nothing", "--from", str(game), str(out)]) == 2
