"""The command that writes a chosen battle to look at."""

from pathlib import Path

import pytest
from report_files import written

from crucible import look
from scenarios.library import opened


def test_a_chosen_battle_is_written(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    asked = "--seed 4 --map golden-pit --dial start=stone --ally Teutons --enemy Franks --enemy Goths --goal raze"
    modifiers = "--global cheap_siege --boon head_start --curse 2:fast_hands:2 --mark 12"
    assert look.main([str(tmp_path), "--name", "a-look", *asked.split(), *modifiers.split()]) == 0
    scenario = opened(tmp_path / "a-look.aoe2scenario")
    players = scenario.player_manager.players
    assert scenario.player_manager.active_players == 4
    assert [players[n].tribe_name for n in (1, 2, 3, 4)] == ["Britons", "Teutons", "Franks", "Goths"]
    assert "const int cMark = 12;" in scenario.trigger_manager.triggers[0].effects[0].message
    assert "Goths" in capsys.readouterr().out


@pytest.mark.parametrize(
    "asked", ["--global nothing", "--curse 3:fast_hands", "--boon fast_hands", "--map arabia --dial middle=gold"]
)
def test_what_there_is_not_is_refused(tmp_path: Path, asked: str) -> None:
    with pytest.raises(SystemExit):
        _ = look.main([str(tmp_path), "--enemy", "Franks", *asked.split()])
    assert not list(tmp_path.iterdir())


def test_a_report_can_be_read(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    file = tmp_path / "x.xsdat"
    _ = file.write_bytes(written(12, 60, 1, ((1, 0, 0, 0.0), (2, 0, 1, 0.5))))
    assert look.main(["--read", str(file), "--mark", "12"]) == 0
    assert "won" in capsys.readouterr().out.lower()


def test_upgrades_of_the_store_are_written_for_the_player(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert look.main([str(tmp_path), "--upgrade", "granary:2", "--upgrade", "settlers:1"]) == 0
    you, enemy = (line for line in capsys.readouterr().out.splitlines() if "(you)" in line or "(computer)" in line)
    assert "upgrade" in you
    assert "upgrade" not in enemy
    with pytest.raises(SystemExit):
        _ = look.main([str(tmp_path), "--upgrade", "no_such:1"])
