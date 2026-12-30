"""Reads Capture (Yamato 3) as it is built: the villages of your ally, your Temple, and what you see of red."""

from functools import cache

from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from built_missions import readings
from mission_reading import MISSIONS, ended

from ror_missions.comfort import switched_on
from ror_missions.kept import load
from ror_missions.layout import laid_out, wanted
from ror_missions.limits import reachable, researched
from ror_missions.opponents import script_for
from ror_missions.originals import Original

CAPTURE = "yamato-3"
YOU, VILLAGES = 1, 2
VILLAGER, PRIEST = 83, 125


@cache
def _asked() -> Original:
    return wanted(load(MISSIONS[CAPTURE]), CAPTURE, switched_on())


def test_somebody_lives_in_the_villages_so_the_game_keeps_their_owner_in() -> None:
    scenario, _ = laid_out(_asked(), CAPTURE)
    assert any(unit.unit_const == VILLAGER for unit in scenario.unit_manager.units[VILLAGES])


def test_the_villagers_of_your_ally_gather_and_build_nothing() -> None:
    script = script_for(_asked(), CAPTURE, VILLAGES)
    for none in ("food-gatherer-percentage", "wood-gatherer-percentage", "cap-civilian-builders"):
        assert f"sn-{none} 0" in script


def test_your_temple_has_nothing_to_click() -> None:
    written = readings([CAPTURE])[CAPTURE].written
    you = written.players[YOU - 1]
    standing = [each.kind for each in written.objects if each.owner == YOU]
    assert PRIEST not in reachable(you, standing)
    assert not set(researched(you, standing)) - {"Tool Age", "Bronze Age", "Iron Age"}  # Those are done.


def test_neither_of_you_and_the_villages_sees_what_the_other_sees() -> None:
    scenario, _ = ended(CAPTURE, _asked())
    hidden = {
        (effect.source_player, effect.target_player)
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.SET_PLAYER_VISIBILITY
    }
    assert hidden == {(YOU, VILLAGES), (VILLAGES, YOU)}
