"""What the game does not do as it is written, so no file is saved with it."""

from pathlib import Path

import pytest

from scenarios.library import RefusedError, blank, new_trigger, saved


def test_refuses_own_fewer_with_the_flag_not(tmp_path: Path) -> None:
    """The game reads it as if the flag were not there (F-0050)."""
    scenario = blank()
    trigger = new_trigger(scenario, "has one again")
    _ = trigger.new_condition.own_fewer_objects(quantity=0, source_player=2)
    trigger.conditions[0].inverted = 1
    with pytest.raises(RefusedError, match="has one again"):
        saved(scenario, tmp_path / "refused.aoe2scenario")
    assert not list(tmp_path.iterdir())
