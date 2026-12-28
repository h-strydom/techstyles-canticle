import pytest

from crucible import report
from crucible.report import Outcome, Report

MARK = 123456789


def written(*values: int) -> bytes:
    return report.FORM.pack(*values)


def of_the_match(you: int, enemy: int, winner: int, second: int = 700) -> Report:
    return report.read(written(report.MAGIC, report.VERSION, MARK, second, you, enemy, winner), MARK)


@pytest.mark.parametrize(("you", "enemy"), [(1, 1), (1, 0), (0, 1)])
def test_a_running_match_has_no_winner_even_when_the_game_names_a_leader(you: int, enemy: int) -> None:
    assert of_the_match(you, enemy, winner=2) == Report(Outcome.PLAYING, 700)


@pytest.mark.parametrize(
    ("winner", "outcome"),
    [(1, Outcome.WON), (2, Outcome.LOST), (0, Outcome.NO_WINNER), (-1, Outcome.NO_WINNER)],
)
def test_an_ended_match_is_won_or_lost_only_by_the_named_winner(winner: int, outcome: Outcome) -> None:
    assert of_the_match(0, 0, winner) == Report(outcome, 700)


@pytest.mark.parametrize(
    "content",
    [
        b"",
        written(report.MAGIC, report.VERSION, MARK, 1, 0, 0, 1)[:-1],
        written(report.MAGIC, report.VERSION, MARK + 1, 1, 0, 0, 1),
        written(report.MAGIC, 1, MARK, 1, 0, 0, 1),
        written(0, report.VERSION, MARK, 1, 0, 0, 1),
    ],
    ids=["empty", "half written", "another battle", "another version", "not ours"],
)
def test_what_is_not_a_report_of_this_battle_says_nothing(content: bytes) -> None:
    assert report.read(content, MARK) == Report(Outcome.NOT_SEEN)


def test_the_script_holds_the_number_of_the_battle() -> None:
    text = report.script(MARK)
    assert f"const int cMark = {MARK};" in text
    assert text.count("xsWriteInt(") == report.FORM.size // 4
    assert f"xsWriteInt({report.MAGIC});" in text
    assert f"xsWriteInt({report.VERSION});" in text


@pytest.mark.parametrize("mark", [0, 10**9])
def test_a_number_that_a_script_cannot_hold_is_refused(mark: int) -> None:
    with pytest.raises(ValueError, match="9 digits"):
        _ = report.script(mark)
