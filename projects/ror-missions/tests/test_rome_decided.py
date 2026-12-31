"""What was decided for the Roman campaigns before their first test (4394)."""

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import MISSIONS

from ror_missions.changes import ALLY
from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import load
from ror_missions.layout import laid_out, wanted
from ror_missions.names import object_name
from scenarios.library import Trigger

YOU = 1
ROMAN = ("the-rise-of-rome", "ave-caesar", "imperium-romanum", "enemies-of-rome", "the-first-punic-war")
# Allies whose sight stays shared, each with its reason.
SIGHT_STAYS = {
    (
        "enemies-of-rome-3",
        3,
    ): "The hint asks you to research Writing to see through him, and a cut might stop that too.",
}


def _allies() -> list[tuple[str, int]]:
    """Give every computer player of a Roman mission whom you see as an ally, or who sees you as one."""
    found: list[tuple[str, int]] = []
    for name in (each for each in MISSIONS if each.startswith(ROMAN)):
        players = wanted(load(MISSIONS[name]), name, switched_on()).players
        you = players[0]
        found += [
            (name, other.number)
            for other in players[1:]
            if ALLY in (you.stances[other.number - 1], other.stances[you.number - 1])
        ]
    return found


def _ended(mission: str) -> tuple[list[Trigger], dict[int, int], dict[int, int]]:
    original = load(MISSIONS[mission])
    scenario, numbers = laid_out(wanted(original, mission, switched_on()), mission)
    _ = end(scenario, original, numbers, mission, switched_on())  # From the bare original, as the build does.
    owners = {unit.reference_id: owner for owner, units in enumerate(scenario.unit_manager.units) for unit in units}
    return scenario.trigger_manager.triggers, numbers, owners


@pytest.mark.parametrize(("mission", "ally"), _allies())
def test_your_sight_and_that_of_an_ally_are_cut_unless_a_reason_is_written(mission: str, ally: int) -> None:
    hidden = {
        (effect.source_player, effect.target_player)
        for trigger in _ended(mission)[0]
        for effect in trigger.effects
        if effect.effect_type == EffectId.SET_PLAYER_VISIBILITY
    }
    cut = {(YOU, ally), (ally, YOU)} <= hidden
    assert cut != ((mission, ally) in SIGHT_STAYS)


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
