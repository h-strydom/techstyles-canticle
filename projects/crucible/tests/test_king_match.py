"""The short match for the tester: written into the folder of a player, and its report read back."""

from pathlib import Path

from report_files import written
from test_session import player_folder
from xs_checker import judged

from crucible import king_match, report
from scenarios.library import Trigger, opened

CHAMPION, KING, TOWN_CENTER, CREATE_OBJECT, SEND_CHAT, MODIFY = 567, 434, 109, 11, 3, 51
CHANGE_VARIABLE = 56


def _ids(trigger: Trigger) -> set[int]:
    return {each.effect_type for each in trigger.effects}


def test_the_kings_that_fall_cannot_hide_and_each_way_reaches_one(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert king_match.main(["write", "--profile", str(tmp_path)]) == 0
    scenario = opened(profile.scenario(king_match.NAME))
    units = scenario.unit_manager.get_player_units
    assert [u for u in units(1) if u.unit_const == CHAMPION]
    assert not [u for player in (2, 3, 4, 5, 7) for u in units(player) if u.unit_const == TOWN_CENTER]
    effects = [e for t in scenario.trigger_manager.triggers for e in t.effects]
    held = {e.source_player for e in effects if e.effect_type == MODIFY and e.object_list_unit_id == KING}
    assert held >= {2, 3, 4, 5, 7}
    assert {e.source_player for e in effects if e.effect_type == CREATE_OBJECT} == {1, 6, 7, 8}
    # At the King that both reach, you are clearly more than your ally.
    both = [t for t in scenario.trigger_manager.triggers if CREATE_OBJECT in _ids(t) and CHANGE_VARIABLE not in _ids(t)]
    (come,) = [by for t in both if {1, 6} <= set(by := [e.source_player for e in t.effects])]
    assert come.count(1) >= 2 * come.count(6)
    # One player is put out in the very trigger that brings his men, and they outnumber yours.
    (late,) = [t for t in scenario.trigger_manager.triggers if _ids(t) >= {CHANGE_VARIABLE, CREATE_OBJECT}]
    (out,) = [e for e in late.effects if e.effect_type == CHANGE_VARIABLE]
    brought = [e.source_player for e in late.effects if e.effect_type == CREATE_OBJECT]
    assert brought.count(out.variable + 1) > brought.count(1) > 0
    # With the line of the script for each of the four Kings, the tester reads no more than eight.
    assert len([e for e in effects if e.effect_type == SEND_CHAT]) + 5 <= 8


def test_the_match_to_watch_has_a_full_army_for_each_of_eight(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert king_match.main(["crowd", "--profile", str(tmp_path)]) == 0
    units = opened(profile.scenario(king_match.CROWD)).unit_manager.get_player_units
    assert all(sum(u.unit_const == CHAMPION for u in units(player)) >= 200 for player in range(1, 9))


def test_the_report_says_who_killed_whom(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    assert "No report" in king_match.read(profile)[0]
    players = tuple((team, 1, 0, -1) for team in (1, 2, 3, 4, 1, 6))
    numbers = [{}, {"king_killed_by": 1}, {"king_killed_by": 4}, {"king_killed_by": 1}, {"king_killed_by": 0}, {}]
    numbers[1] |= {"king_aim_most": 14, "king_aim_second": 3}
    content = written(king_match.MARK, 90, 0, players, numbers=numbers, version=report.VERSION)
    _ = profile.report(king_match.NAME).write_bytes(content)
    franks, goths, mongols, celts, turks = king_match.read(profile)[1:]
    assert "you" in franks
    assert "14" in franks
    assert "3" in franks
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
    assert judged(script).returncode == 0
