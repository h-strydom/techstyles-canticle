"""Each offer of boons has a number of its own, so a second click cannot take from an offer that was never seen."""

from pathlib import Path

from test_run_asked import greedy
from test_run_screen import table

from crucible.melee import pool, prices
from crucible.run import prices as run_prices
from crucible.run.rules import Rules, missing


def test_a_second_pick_of_the_same_offer_takes_nothing(tmp_path: Path) -> None:
    melee, run = table(tmp_path, greedy())  # Greedy gives a second pick after each battle
    _ = run.page()
    _ = run.play()
    _ = run.pretend("won")
    _ = run.seen()
    first = run.page()
    assert first.offer
    second = run.pick(first.offer_number, 0)
    assert second.offer
    assert second.offer_number != first.offer_number
    assert run.pick(first.offer_number, 0) == second
    kept = melee.kept().run
    assert kept
    assert len(kept.picks) == 2  # Greedy, and the one that was picked
    assert not run.pick(second.offer_number, 0).offer


def test_a_run_can_be_opened_with_what_matches_have_shown() -> None:
    """Three common boons were missing, so nobody saw The Crucible."""
    found = pool.offered(pool.load(), Path(__file__).parents[3])
    shipped = Rules(found, prices.load(), run_prices.load())
    assert missing(shipped) == ()
    assert any(each.wild for each in found.modifiers)


def test_a_battle_of_a_run_shows_its_goal_and_then_the_signs_of_its_map(tmp_path: Path) -> None:
    _, run = table(tmp_path, greedy())
    for battle in run.page().battles:
        assert battle.signs[0].words == battle.goal
        assert battle.signs[0].art
        assert all(each.row in ("resources", "map", "start") for each in battle.signs)
