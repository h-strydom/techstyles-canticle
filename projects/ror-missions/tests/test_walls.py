"""Walls and towers in the missions about farming, as the original allows them.

The owner, 2026-12-28: "Allow them, as in the original". Both missions stop at the Tool Age.
"""

import pytest
from mission_reading import MISSIONS, ended

from ror_missions.changes import on_top_of
from ror_missions.conversion import switched
from ror_missions.kept import load

FARMING = ("ascent-of-egypt-4", "ascent-of-egypt-6")


@pytest.mark.parametrize("mission", FARMING)
def test_nothing_is_switched_off_that_the_original_allows_of_walls_and_towers(mission: str) -> None:
    original = load(MISSIONS[mission])
    ours = on_top_of(original, mission).players[0]
    assert not {"Walls", "Towers"} & {*original.players[0].switched_off, *ours.switched_off}


@pytest.mark.parametrize("mission", FARMING)
def test_the_built_mission_lets_the_person_research_them(mission: str) -> None:
    scenario, _ = ended(mission, on_top_of(load(MISSIONS[mission]), mission))
    theirs = scenario.player_manager.players[1].disabled_techs
    assert not set(switched(("Walls", "Towers"), "technologies")) & {int(each) for each in theirs or []}
