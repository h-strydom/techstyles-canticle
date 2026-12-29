"""How far an enemy is broken, as the script of a battle counts it."""

import pytest
from xs_measure import Match


def test_the_part_that_you_destroyed_of_all_he_had() -> None:
    match = Match((1, 2))
    match.holds(2, 1000)
    match.second()
    match.holds(2, 800, lost=200)
    match.you_destroyed(200)
    match.second()
    assert match.broken(2) == pytest.approx(0.2)


@pytest.mark.parametrize("left", [0, 10], ids=["all gone", "next to nothing left"])
def test_what_vanishes_without_being_lost_does_not_make_one_kill_the_whole_enemy(left: float) -> None:
    """He resigns, or his things are cleared when his King dies."""
    match = Match((1, 2))
    match.holds(2, 1000)
    match.second()
    match.holds(2, 950, lost=50)
    match.you_destroyed(50)
    match.second()
    match.holds(2, left, lost=50)
    match.second()
    assert match.broken(2) == pytest.approx(0.05)


def test_what_your_ally_destroys_is_not_yours() -> None:
    match = Match((1, 1, 2))
    match.holds(3, 1000)
    match.second()
    match.holds(3, 400, lost=600)
    match.second()
    assert match.broken(3) == 0


def test_what_enemies_destroy_of_each_other_is_not_yours() -> None:
    match = Match((1, 2, 3))
    match.holds(2, 1000)
    match.holds(3, 1000)
    match.second()
    match.holds(2, 700, lost=300)
    match.holds(3, 900, lost=100)
    match.you_destroyed(100)
    match.second()
    assert match.broken(2) + match.broken(3) == pytest.approx(0.1)
