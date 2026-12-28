import threading
from pathlib import Path

import pytest
from test_session import game_writes, mark_in, player_folder

from crucible import report, scenario_file
from crucible.battle import Battle
from crucible.field import ENEMY, YOU, Kind
from crucible.session import SCENARIO, Session

LOST = (0, 0, 2, 900, 1, 0)  # you in, enemy in, winner, second, you defeated, enemy defeated
WON = (0, 0, 1, 900, 0, 1)


def test_the_enemy_of_a_short_battle_has_more_than_houses() -> None:
    # F-0016: a player with only Houses is defeated at once, so the battle was over before it began.
    kinds = {t.kind for t in Battle(seed=1, mark=1, short=True).field().things if t.player == ENEMY}
    assert Kind.BARRACKS in kinds


@pytest.mark.parametrize("leader", [YOU, ENEMY], ids=["quit while ahead", "quit while behind"])
def test_an_end_in_which_nobody_is_defeated_is_no_result(tmp_path: Path, leader: int) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    _ = session.play()
    game_writes(profile, mark_in(profile), 0, 0, leader, 900, 0, 0)
    assert session.view().outcome == "no winner"


def test_a_match_that_was_over_before_it_began_ends_the_waiting_and_is_not_won(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    _ = session.play()
    game_writes(profile, mark_in(profile), 0, 0, YOU, -1, 0, 1)
    assert session.view().outcome == "no winner"


def test_a_play_that_fails_loses_no_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    _ = session.play()
    game_writes(profile, mark_in(profile), *LOST)

    def fails(_battle: Battle, _path: Path) -> None:
        raise OSError("the disk is full")

    monkeypatch.setattr(scenario_file, "write", fails)
    view = session.play()
    assert (view.outcome, view.error) == ("lost", "the disk is full")
    assert profile.report(SCENARIO).is_file()


def test_a_late_look_at_one_battle_does_not_decide_the_next(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)

    def nothing(_battle: Battle, _path: Path) -> None:
        pass

    monkeypatch.setattr(scenario_file, "write", nothing)  # so that Play takes no time
    _ = session.play()
    real_read = report.read
    others: list[threading.Thread] = []

    def play_while_reading(_content: bytes, _mark: int) -> report.Report:
        monkeypatch.setattr(report, "read", real_read)
        others.append(threading.Thread(target=session.play))
        others[0].start()
        others[0].join(timeout=2)  # with the lock it waits for us, and without it is done long before
        return report.Report(report.Outcome.WON, 900)

    monkeypatch.setattr(report, "read", play_while_reading)
    _ = profile.report(SCENARIO).write_bytes(b"battle A")
    _ = session.view()
    others[0].join()
    assert session.view().outcome == "not seen"


def test_no_half_done_scenario_stays_when_it_cannot_take_its_place(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def held(_self: Path, _target: Path) -> Path:
        raise PermissionError("the game holds the file")

    monkeypatch.setattr(Path, "replace", held)
    with pytest.raises(PermissionError):
        scenario_file.write(Battle(seed=1, mark=1), tmp_path / "battle.aoe2scenario")
    assert list(tmp_path.iterdir()) == []


def test_the_view_says_which_folder_of_a_player_was_taken(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "222")
    session = Session(profile.folder)
    assert "222" in session.play().folder
