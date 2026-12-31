"""The short match for the tester: written into the folder of a player, and its report read back."""

import subprocess
import sys
from importlib.resources import files
from pathlib import Path

from report_files import written
from test_session import player_folder

from crucible import king_match, report
from scenarios.library import opened

CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")
CHAMPION, CREATE_OBJECT, CREATE_GARRISONED = 567, 11, 49


def test_the_match_has_your_fighters_and_later_those_of_a_computer(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert king_match.main(["write", "--profile", str(tmp_path)]) == 0
    scenario = opened(profile.scenario(king_match.NAME))
    assert [u for u in scenario.unit_manager.get_player_units(1) if u.unit_const == CHAMPION]
    later = [e for t in scenario.trigger_manager.triggers for e in t.effects if e.effect_type == CREATE_OBJECT]
    assert {e.source_player for e in later} == {1, 4, 6}
    assert [e for t in scenario.trigger_manager.triggers for e in t.effects if e.effect_type == CREATE_GARRISONED]


def test_the_report_says_who_killed_whom(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert "No report" in king_match.read(profile)[0]
    players = tuple((team, 1, 0, -1) for team in (1, 2, 3, 4, 5, 6))
    numbers = [{}, {"king_killed_by": 1}, {"king_killed_by": 4}, {"king_killed_by": 1}, {"king_killed_by": 0}, {}]
    content = written(king_match.MARK, 90, 0, players, numbers=numbers, version=report.VERSION)
    _ = profile.report(king_match.NAME).write_bytes(content)
    franks, goths, mongols, celts, turks = king_match.read(profile)[1:]
    assert "you" in franks
    assert "Mongols" in goths
    assert "you" in mongols
    assert "nobody" in celts
    assert "stands" in turks


def test_the_report_shows_what_taking_a_king_did_and_what_was_cleared(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    you = {
        "king_stock_before": 500,
        "king_stock_after": 1234,
        "king_gathered_before": 800,
        "king_gathered_after": 1534,
        "king_trickle": 30,
        "population_limit": 210,
        "kills": 41,
        "kills_cleared": 9,
        "razings": 17,
        "razings_cleared": 6,
    }
    players = tuple((team, 1, 0, -1) for team in (1, 2, 3, 4))
    content = written(king_match.MARK, 90, 0, players, numbers=[you], version=report.VERSION)
    _ = profile.report(king_match.NAME).write_bytes(content)
    said = "\n".join(king_match.read(profile))
    for number in (500, 1234, 734, 30, 210, 41, 9, 17, 6):
        assert str(number) in said


def test_the_scripts_of_the_match_pass_the_check_of_the_game(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert king_match.main(["write", "--profile", str(tmp_path)]) == 0
    triggers = opened(profile.scenario(king_match.NAME)).trigger_manager.triggers
    text = "\n".join(str(each.message) for each in triggers[0].effects)
    assert "rule crucibleAim" in text
    script = tmp_path / "match.xs"
    _ = script.write_text(text, encoding="utf-8")
    checker = str(files("AoE2ScenarioParser") / CHECKER)
    assert subprocess.run([checker, str(script)], capture_output=True, check=False).returncode == 0
