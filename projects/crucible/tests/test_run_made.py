"""A battle of a run whose map cannot be made does not block the run and costs nothing."""

from dataclasses import replace

from run_rules import RULES, due

from crucible.maps.make import NoMapError
from crucible.melee.model import Rolled
from crucible.melee.pool import Pool
from crucible.melee.yours import Yours
from crucible.run import progress
from crucible.run.made import build
from crucible.run.rules import Rules


def _never(*seeds: int) -> Rules:
    """Give the rules in which no map of these seeds can be made."""

    def fails(battle: Rolled, _pool: Pool, _mine: Yours) -> None:
        if battle.seed in seeds:
            raise NoMapError("made up")

    return replace(RULES, build=fails)


def test_a_battle_without_a_map_is_not_dealt() -> None:
    first = progress.open_run(due(), RULES, 1)
    assert first.run
    bad = first.run.battles[0].seed
    again = progress.open_run(due(), _never(bad), 1)
    assert again.run
    assert bad not in {each.seed for each in again.run.battles}


def test_a_battle_that_fails_at_play_is_rolled_anew_inside_its_theme() -> None:
    save = progress.open_run(due(), RULES, 1)
    assert save.run
    old = save.run.battles[0]
    found = progress.play(save, _never(old.seed))
    assert found.run
    new = found.run.battles[0]
    assert new.seed != old.seed
    assert (found.run.theme, found.run.stage, found.run.lost, found.runs) == (save.run.theme, 0, 0, 1)
    assert found.run.mark
    assert found.run.battles[1:] == save.run.battles[1:]
    assert new.number == old.number


def test_a_run_of_which_nothing_can_be_made_ends_and_stays_due() -> None:
    def fails(battle: Rolled, _pool: Pool, _mine: Yours) -> None:
        raise NoMapError(f"no map for {battle.seed}")

    save = progress.open_run(due(), RULES, 1)
    found = progress.make_sure(save, replace(RULES, build=fails))
    assert (found.run, found.runs) == (None, 1)


def test_a_real_run_has_battles_that_can_be_made() -> None:
    save = progress.open_run(due(), replace(RULES, build=build), 3)
    assert save.run
    assert len(save.run.battles) == len(RULES.run.rungs)
