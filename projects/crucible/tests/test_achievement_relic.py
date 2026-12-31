"""The Relic that an achievement puts into your Monastery counts among the Relics on the map."""

from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from test_report_numbers import told
from xs_report import Match

from crucible import scenario_relic
from scenarios.library import blank

RELICS = 285


def test_a_relic_that_was_given_is_one_more_to_hold() -> None:
    scenario = blank()
    scenario.map_manager.map_size = 120
    scenario_relic.put(scenario, RELICS, "test")
    match = Match((1, 2))
    match.holds(100)
    match.counts[0, RELICS] = 4
    match.second(1)
    assert told(match).players[0].numbers["relics_on_map"] == 4  # not before it is there
    for effect in scenario.trigger_manager.triggers[-1].effects:  # the first Monastery stands
        if effect.effect_type == EffectId.CHANGE_VARIABLE:
            match.variables[effect.variable] = int(effect.quantity)
    match.counts[0, RELICS] = 3  # a Monk carries one off
    match.second(600)
    assert told(match).players[0].numbers["relics_on_map"] == 5
