"""The look of the players. What nobody owns is made anew for the person who finds it (test_handover.py)."""

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.conversion import civilization
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.originals import AGES
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
FIRST_AGE = 2  # As the file counts the Stone Age.
NOBODY = 0


def _all(scenario: Scenario) -> list[Trigger]:
    triggers: list[Trigger] = scenario.trigger_manager.triggers
    return triggers


def _researched(triggers: list[Trigger]) -> list[int]:
    return [
        effect.technology
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.RESEARCH_TECHNOLOGY and effect.source_player == NOBODY
    ]


@pytest.mark.parametrize("mission", MISSIONS)
def test_nobody_is_given_no_age_and_nothing_to_research(mission: str) -> None:
    """A building of nobody keeps its flat look whatever nobody has, so none of it is of any use (handover.py)."""
    scenario, _ = ended(mission, MISSIONS[mission])
    fresh, _ = laid_out(MISSIONS[mission], mission)
    assert not _researched(_all(scenario))
    nobody, before = scenario.player_manager.players[NOBODY], fresh.player_manager.players[NOBODY]
    assert (nobody.architecture_set, nobody.starting_age) == (before.architecture_set, before.starting_age)


@pytest.mark.parametrize("mission", MISSIONS)
def test_every_player_has_the_architecture_and_the_age_of_the_original(mission: str) -> None:
    original = MISSIONS[mission]
    scenario, _ = ended(mission, original)
    for player in original.players:
        seat = scenario.player_manager.players[player.number]
        his = civilization(player.civilization)
        assert (seat.civilization, seat.architecture_set) == (his, his)
        assert seat.starting_age == FIRST_AGE + AGES.index(player.age)
