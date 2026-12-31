"""The switch that sends a few soldiers of the computer to a site. It is off until a match decides."""

from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from feature_maps import of

from crucible.sites import lure, place, triggers
from crucible.sites.data import BY_ID
from scenarios.library import Scenario, blank


def _written(*, lured: bool) -> Scenario:
    field = place.on(of("arabia-2", 3), [BY_ID["villagers"]])
    scenario = blank()
    scenario.map_manager.map_size = field.size
    triggers.add(scenario, field, ["a", "b", "c"])
    if lured:  # what the switch adds beside the sites
        lure.add(scenario, field)
    return scenario


def _sends(scenario: Scenario) -> list[tuple[int, int, int, int]]:
    """Give for each sending: who, how many, and how many he has at home at least, and where home begins."""
    return [
        (
            effect.source_player,
            effect.max_units_affected,
            max(c.quantity for c in trigger.conditions if c.source_player == effect.source_player and c.area_x1 >= 0),
            effect.area_x1,
        )
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.ATTACK_MOVE
    ]


def test_nobody_is_sent_unless_the_switch_is_on() -> None:
    assert not _sends(_written(lured=False))


def test_only_computers_send_a_few_from_home_and_keep_more_there() -> None:
    sends = _sends(_written(lured=True))
    assert {who for who, _, _, _ in sends} == {2, 3}
    for _, sent, there, west in sends:
        assert there >= 2 * sent
        assert west >= 0
