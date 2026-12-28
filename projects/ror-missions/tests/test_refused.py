"""What the game does not do as it is written, so no mission is saved with it."""

from pathlib import Path

import pytest

from ror_missions import layout
from ror_missions.comfort import Comfort
from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import convert
from scenarios.library import Scenario, new_trigger


def test_no_mission_is_saved_with_own_fewer_and_the_flag_not(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The game reads it as if the flag were not there (F-0050). The command ends such a case with the code 2."""

    def tell(scenario: Scenario, *_others: object) -> None:
        trigger = new_trigger(scenario, "has one again")
        _ = trigger.new_condition.own_fewer_objects(quantity=0, source_player=2)
        trigger.conditions[0].inverted = 1

    monkeypatch.setattr(layout, "_tell", tell)
    with pytest.raises(UnreadableError, match="has one again"):
        _ = convert(next(iter(all_missions(KEPT))), tmp_path, Comfort())
    assert not list(tmp_path.iterdir())
