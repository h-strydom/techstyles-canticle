"""Two units on one button of one building hide each other, so neither a plan nor a battle takes both."""

from dataclasses import replace
from pathlib import Path

import pytest

from crucible.civs.load import load
from crucible.give.commands import UndeliverableError
from crucible.give.versions import of_versions
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES
from crucible.scenario_file import write

# Both are trained at the Archery Range.
_BOTH = (("jurchens/grenadier", "normal"), ("wei/xianbei_raider", "normal"))


def test_a_plan_refuses_two_units_on_one_button() -> None:
    with pytest.raises(UndeliverableError):
        _ = of_versions(load(), _BOTH)


def test_a_battle_refuses_two_units_on_one_button(tmp_path: Path) -> None:
    rolled = Rolled(1, 1, DIFFICULTIES[0], 0, Side.APART, (Enemy("Franks"),))
    battle = replace(battle_of(rolled, Pool(), 7), pieces=_BOTH)

    with pytest.raises(UndeliverableError):
        write(battle, tmp_path / "battle.aoe2scenario")


@pytest.mark.parametrize(
    "both",
    [
        (("poles/winged_hussar", "normal"), ("lithuanians/winged_hussar", "normal")),  # one unit
        (("jurchens/grenadier", "normal"), ("italians/condottiero", "normal")),  # two buildings
    ],
)
def test_one_unit_twice_or_two_buildings_are_taken(both: tuple[tuple[str, str], ...]) -> None:
    assert of_versions(load(), both)
