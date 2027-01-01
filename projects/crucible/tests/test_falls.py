"""When each player fell, and what you still had, as the script of a battle counts them."""

from report_files import written
from xs_report import Match

from crucible import report


def test_a_player_falls_once_at_the_second_at_which_it_was_first_seen() -> None:
    match = Match((1, 2, 3))
    match.second(10)
    match.is_out(2)
    match.second(20)
    match.second(30)
    match.is_out(1)
    match.second(40)
    assert [match.fell(n) for n in (1, 2, 3)] == [40, 20, -1]


def test_what_you_still_have_is_kept_from_while_you_were_in_the_game() -> None:
    match = Match((1, 2))
    match.holds(500)
    match.second(1)
    match.leave(1)
    match.holds(0)  # what the game counts for one who left was not seen
    match.second(2)
    assert match.left() == 500


def test_nothing_left_is_seen_while_you_are_still_in_the_game() -> None:
    match = Match((1, 2))
    match.holds(500)
    match.second(1)
    match.holds(0)
    match.second(2)
    assert match.left() == 0


def test_a_game_that_counts_nothing_for_you_does_not_read_as_nothing_left() -> None:
    match = Match((1, 2))
    match.second(1)
    assert match.left() < 0


def test_who_leaves_without_a_defeat_is_gone_from_then_on() -> None:
    """You resign beside an ally: the game names nobody defeated, and an enemy who falls later is not yours."""
    match = Match((1, 1, 2))
    match.second(100)
    match.leave(1)
    match.second(200)
    match.is_out(3)
    match.second(300)
    players = tuple((team, int(n != 1), int(n == 3), match.fell(n)) for n, team in enumerate((1, 1, 2), start=1))
    assert report.read(written(1, 300, 0, players), 1).defeated == (False,)


def test_you_have_nothing_left_once_your_king_has_fallen_and_you_are_cleared() -> None:
    match = Match((1, 2, 3))
    match.holds(900.0)
    match.second(50)
    match.is_out(1)
    match.second(51)
    assert match.left() > 0  # one who leaves is called defeated too, and is out at once
    match.second(52)
    match.second(53)
    assert match.left() == 0
