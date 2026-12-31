"""What was decided for the Roman campaigns before their first test (4394)."""

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import MISSIONS
from script_model.run import look

from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import load
from ror_missions.layout import laid_out, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from scenarios.library import Trigger

YOU = 1


def _ended(mission: str) -> tuple[list[Trigger], dict[int, int], dict[int, int]]:
    original = load(MISSIONS[mission])
    scenario, numbers = laid_out(wanted(original, mission, switched_on()), mission)
    _ = end(scenario, original, numbers, mission, switched_on())  # From the bare original, as the build does.
    owners = {unit.reference_id: owner for owner, units in enumerate(scenario.unit_manager.units) for unit in units}
    return scenario.trigger_manager.triggers, numbers, owners


# Whether you can have a Government Center there, and so research Writing.
LATE_WITH_AN_ALLY = {
    "the-rise-of-rome-5": True,
    "the-rise-of-rome-6": True,
    "imperium-romanum-2": True,  # Villagers of nobody join you.
    "imperium-romanum-3": True,
    "imperium-romanum-5": True,
}
WRITING = 19


@pytest.mark.parametrize(("mission", "again"), LATE_WITH_AN_ALLY.items())
def test_an_ally_of_a_late_start_is_seen_only_after_writing(mission: str, again: bool) -> None:
    you = wanted(load(MISSIONS[mission]), mission, switched_on()).players[0]
    assert "Writing" in you.switched_off
    given_back = any(
        effect.effect_type == EffectId.ENABLE_DISABLE_TECHNOLOGY and effect.technology == WRITING and effect.enabled
        for trigger in _ended(mission)[0]
        for effect in trigger.effects
    )
    assert given_back == again


def test_the_far_villagers_of_the_alps_join_you_when_you_reach_them_and_you_are_told() -> None:
    name = "enemies-of-rome-1"
    triggers, numbers, owners = _ended(name)
    villagers = {
        numbers[each.id] for each in load(MISSIONS[name]).players[0].objects if object_name(each.kind) == "Villager"
    }
    assert len(villagers) == 4
    assert {owners[number] for number in villagers} == {0}
    handing = [
        trigger
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.CHANGE_OWNERSHIP and villagers & set(effect.selected_object_ids)
    ]
    assert handing
    messages = [
        effect.message
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS
    ]
    assert [each for each in messages if "Villager" in each and "joined you" in each]


def test_syracuse_is_won_by_the_legions_alone() -> None:
    """To defeat everybody would take the death of Archimedes, and that loses."""
    triggers = _ended("the-rise-of-rome-3")[0]
    yours = [
        trigger
        for trigger in triggers
        if any(e.effect_type == EffectId.DECLARE_VICTORY and e.source_player == YOU for e in trigger.effects)
    ]
    assert yours
    assert all(any(c.condition_type != ConditionId.PLAYER_DEFEATED for c in each.conditions) for each in yours)
    objectives = [each.short_description for each in triggers if each.display_as_objective]
    assert not [each for each in objectives if "all enemies" in each]


@pytest.mark.parametrize(("name", "fleet"), [("the-first-punic-war-2", 2), ("the-first-punic-war-3", 3)])
def test_the_roman_transport_of_mylae_and_tunis_has_its_warships_beside_it(name: str, fleet: int) -> None:
    """Mylae's source: warships come first, a transport behind them. Tunis: "never sends a transport alone"."""
    assert "gl-escort-far" in script_for(wanted(load(MISSIONS[name]), name, switched_on()), name, fleet)


@pytest.mark.parametrize("name", ["the-first-punic-war-2.2", "the-first-punic-war-3.3"])
def test_no_ship_of_a_new_wave_gets_the_order_of_the_escort_too(name: str) -> None:
    """The wave was picked in the pass in which the escort had ordered the same ships."""
    found, _ = look(name)
    assert not [each for each in found if each.check == "orders"]
