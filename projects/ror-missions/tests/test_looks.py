"""The Conquest of Crete: the town that you find was Egyptian and of the first age (the owner, 2026-12-27).

Buildings of nobody keep their look when they become yours. So nobody has your architecture and your age.
"""

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.conversion import civilization
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.originals import AGES
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
CRETE = "glory-of-greece-3"
FIRST_AGE = 2  # As the file counts the Stone Age.
NOBODY = 0
AGE_TECHNOLOGIES = (101, 102, 103)  # Tool, Bronze and Iron Age.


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


def _handing(scenario: Scenario) -> list[int]:
    triggers = _all(scenario)
    return [
        place
        for place, trigger in enumerate(triggers)
        if any(effect.effect_type == EffectId.CHANGE_OWNERSHIP for effect in trigger.effects)
    ]


def test_the_town_on_crete_is_greek_and_of_the_bronze_age() -> None:
    scenario, _ = ended(CRETE, MISSIONS[CRETE])
    nobody = scenario.player_manager.players[NOBODY]
    assert nobody.architecture_set == civilization(MISSIONS[CRETE].players[0].civilization)
    assert nobody.starting_age == FIRST_AGE + 2
    triggers = _all(scenario)
    assert _researched(triggers) == [101, 102]
    (age,) = (place for place, trigger in enumerate(triggers) if _researched([trigger]))
    assert not triggers[age].conditions  # At once, and before anything changes hands.
    assert age < min(_handing(scenario))


@pytest.mark.parametrize("mission", MISSIONS)
def test_what_waits_for_you_looks_like_your_own(mission: str) -> None:
    """Every mission with a camp of nobody that becomes yours, and no other."""
    original = MISSIONS[mission]
    scenario, _ = ended(mission, original)
    person = original.players[0]
    if not _handing(scenario):
        assert not _researched(_all(scenario))
        return
    age = AGES.index(person.age)
    nobody = scenario.player_manager.players[NOBODY]
    assert (nobody.architecture_set, nobody.starting_age) == (civilization(person.civilization), FIRST_AGE + age)
    assert _researched(_all(scenario)) == list(AGE_TECHNOLOGIES[:age])


@pytest.mark.parametrize("mission", MISSIONS)
def test_every_player_has_the_architecture_and_the_age_of_the_original(mission: str) -> None:
    original = MISSIONS[mission]
    scenario, _ = ended(mission, original)
    for player in original.players:
        seat = scenario.player_manager.players[player.number]
        his = civilization(player.civilization)
        assert (seat.civilization, seat.architecture_set) == (his, his)
        assert seat.starting_age == FIRST_AGE + AGES.index(player.age)
