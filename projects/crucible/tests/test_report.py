import struct

import pytest
from report_files import Player, written

from crucible import report
from crucible.report import Outcome, Report

MARK = 123456789


def read(winner: int, players: tuple[Player, ...], *, second: int = 700, difficulty: int = 2) -> Report:
    return report.read(written(MARK, second, winner, players, difficulty=difficulty), MARK)


def duel(you: int, enemy: int, winner: int, defeated: tuple[int, int] = (0, 0)) -> Report:
    return read(winner, ((1, you, defeated[0], -1), (2, enemy, defeated[1], -1)))


@pytest.mark.parametrize(("you", "enemy"), [(1, 1), (1, 0)])
def test_a_running_match_is_not_won_even_when_the_game_names_a_leader(you: int, enemy: int) -> None:
    assert duel(you, enemy, 1).outcome is Outcome.PLAYING


@pytest.mark.parametrize(
    ("winner", "defeated", "outcome"),
    [
        (1, (0, 1), Outcome.WON),
        (2, (1, 0), Outcome.LOST),
        (1, (0, 0), Outcome.NO_WINNER),
        (2, (0, 0), Outcome.NO_WINNER),
        (1, (1, 0), Outcome.LOST),  # a duel: you are destroyed, whoever is named
        (1, (1, 1), Outcome.NO_WINNER),
    ],
)
def test_an_end_is_won_or_lost_by_who_is_defeated(winner: int, defeated: tuple[int, int], outcome: Outcome) -> None:
    found = duel(0, 0, winner, defeated)
    assert (found.outcome, found.second) == (outcome, 700)
    assert f"winner {winner}" in found.said


@pytest.mark.parametrize("winner", [0, 2])
@pytest.mark.parametrize("running", [(0, 0), (1, 0)], ids=["ended", "still running"])
def test_a_goal_that_was_reached_wins_whoever_the_game_names(winner: int, running: tuple[int, int]) -> None:
    """In a match that runs, or one that ends, the game may name who leads by score."""
    assert duel(*running, winner, (0, 1)).outcome is Outcome.WON


def test_being_named_winner_with_an_enemy_still_undefeated_is_not_a_win() -> None:
    """A computer player who gives up is held as defeated (F-0053), so his giving up needs no rule of its own."""
    assert read(1, ((1, 0, 0, -1), (2, 0, 1, -1), (3, 0, 0, -1))).outcome is Outcome.NO_WINNER


def test_you_are_not_the_winner_by_the_name_alone_while_two_enemies_stand() -> None:
    assert read(1, ((1, 0, 0, -1), (2, 0, 0, -1), (3, 0, 0, -1))).outcome is Outcome.NO_WINNER


def test_a_match_that_names_your_ally_without_a_defeat_stays_without_a_result() -> None:
    assert read(2, ((1, 0, 0, -1), (1, 0, 0, -1), (2, 0, 0, -1))).outcome is Outcome.NO_WINNER


def test_a_match_that_was_never_seen_running_is_not_won_by_the_winner_alone() -> None:
    assert read(1, ((1, 0, 0, -1), (2, 0, 0, -1)), second=-1).outcome is Outcome.NO_WINNER


def test_the_report_says_which_enemies_are_defeated() -> None:
    assert read(1, ((1, 1, 0, -1), (1, 1, 1, 9), (2, 0, 1, 9), (3, 1, 0, -1))).defeated == (True, False)


def test_your_side_wins_when_the_game_names_your_ally() -> None:
    fallen_you_and_enemy = ((1, 0, 1, 50), (1, 0, 0, -1), (2, 0, 1, 90))
    assert read(2, fallen_you_and_enemy).outcome is Outcome.WON


def test_with_an_ally_who_still_fights_you_have_not_lost() -> None:
    assert read(3, ((1, 0, 1, 50), (1, 1, 0, -1), (2, 1, 0, -1))).outcome is Outcome.ALLY


def test_out_of_a_match_in_which_others_play_on_it_has_ended_for_you() -> None:
    assert duel(0, 1, 1).outcome is Outcome.NO_WINNER


def test_your_resignation_is_a_loss_even_with_an_ally_left() -> None:
    assert read(3, ((1, 0, 1, 50), (1, 0, 0, -1), (2, 0, 0, -1))).outcome is Outcome.LOST


def test_when_your_whole_side_has_fallen_it_is_lost_though_the_others_still_fight() -> None:
    assert read(2, ((1, 0, 1, 50), (2, 1, 0, -1), (3, 1, 0, -1))).outcome is Outcome.LOST


def test_only_the_enemies_who_fell_while_you_stood_count() -> None:
    """You fell at second 500. One enemy fell before, one in the same second, one after, and one not at all."""
    players = ((1, 0, 1, 500), (2, 0, 1, 90), (3, 0, 1, 500), (4, 0, 1, 501), (5, 1, 0, -1))
    assert read(5, players).defeated == (True, True, False, False)


def test_every_fallen_enemy_counts_while_you_stand() -> None:
    assert read(1, ((1, 1, 0, -1), (2, 0, 1, 900), (3, 1, 0, -1))).defeated == (True, False)


def test_a_report_without_the_seconds_counts_every_fallen_enemy() -> None:
    """A scenario that was written before holds how much was broken in that place (version 5)."""
    players = [(1, 0, 1, 0.0), (2, 0, 1, 0.5), *[(0, 0, 0, 0.0)] * 6]
    values = (report.MAGIC, 5, MARK, 700, 2, 2, 2, *(value for each in players for value in each), 0.0)
    assert report.read(struct.pack("<7i" + "3if" * 8 + "f", *values), MARK).defeated == (True,)


@pytest.mark.parametrize(("number", "name"), [(4, "easiest"), (0, "hardest"), (-1, "extreme"), (9, "")])
def test_the_report_says_the_difficulty_that_was_played(number: int, name: str) -> None:
    assert read(1, ((1, 1, 0, -1), (2, 1, 0, -1)), difficulty=number).difficulty == name


TWO = ((1, 0, 0, -1), (2, 0, 1, -1))


@pytest.mark.parametrize(
    "content",
    [
        b"",
        written(MARK, 1, 1, TWO)[:-1],
        written(MARK + 1, 1, 1, TWO),
        written(MARK, 1, 1, TWO, version=3),
        written(MARK, 1, 1, TWO, magic=0),
        written(MARK, 1, 1, ((1, 0, 0, -1),)),
        written(MARK, 1, 1, ((1, 0, 0, -1), (1, 0, 0, -1))),
    ],
    ids=["empty", "half written", "another battle", "another version", "not ours", "one player", "no enemy"],
)
def test_what_is_not_a_report_of_this_battle_says_nothing(content: bytes) -> None:
    assert report.read(content, MARK) == Report(Outcome.NOT_SEEN)


def test_the_script_holds_the_battle() -> None:
    text = report.script(MARK, (1, 1, 2))
    assert f"const int cMark = {MARK};" in text
    assert "const int cPlayers = 3;" in text
    assert "if (p == 3) {\n        return (2);" in text
    assert f"xsWriteInt({report.MAGIC});" in text
    assert f"xsWriteInt({report.VERSION});" in text


def test_the_script_writes_as_many_values_as_are_read() -> None:
    text = report.script(MARK)
    written = text[text.index("void crucibleWrite() {") :]
    head, each = written.split("for (p = 1; <= 8)")
    in_head = head.count("xsWriteInt(")
    last = 1  # what you still had, after all the players
    per_player = each[: each.index("crucibleWriteTally")].count("xsWrite") - last
    assert (in_head + per_player * report.MOST + last) * 4 == report.FORM.size


@pytest.mark.parametrize(("mark", "teams"), [(0, (1, 2)), (10**9, (1, 2)), (1, (1,)), (1, (1,) * 9)])
def test_what_a_script_cannot_hold_is_refused(mark: int, teams: tuple[int, ...]) -> None:
    with pytest.raises(ValueError, match=r"digits|players"):
        _ = report.script(mark, teams)
