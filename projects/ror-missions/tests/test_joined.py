"""The owner, 2026-12-28, of "A village has joined you": "Never in normal chat, make it a notification - a message in
the middle of the screen." Every hand-over by a trigger says one line there.
"""

from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from scenarios.library import Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
MIDDLE = 1  # The panel of a message, between the top of the screen and its centre.
TOWN, VILLAGE, CAMP = "A town has joined you", "A village has joined you", "A camp has joined you"
LINES = {
    "glory-of-greece-3": [TOWN],
    "glory-of-greece-5": [CAMP],
    "voices-of-babylon-2": [VILLAGE],
    "voices-of-babylon-3": ["Three Composite Bowmen have joined you"] * 2,
    "voices-of-babylon-5": [VILLAGE],
    "voices-of-babylon-6": [
        VILLAGE,
        "Two Catapults have joined you",
        "A Storage Pit has joined you",
        "A Market has joined you",
        "A Temple has joined you",
    ],
    "yamato-1": [VILLAGE],
    "yamato-3": [CAMP, CAMP, "A Heavy Transport has joined you", "A Light Transport has joined you"],
    "yamato-6": [TOWN],
    "reign-of-the-hittites-2": ["Four Villagers have joined you", CAMP, CAMP, CAMP],
    "the-rise-of-rome-4": [CAMP, CAMP, CAMP],
    "ave-caesar-1": [TOWN],
    "imperium-romanum-2": [
        VILLAGE,
        VILLAGE,
        CAMP,
        VILLAGE,
        "Two Houses have joined you",
        "A House has joined you",
        "A Storage Pit has joined you",
        "A Dock has joined you",
    ],
    "imperium-romanum-3": [VILLAGE, "A Granary has joined you"],
}


def _made(mission: str) -> list[Trigger]:
    scenario, _ = ended(mission, MISSIONS[mission])
    triggers: list[Trigger] = scenario.trigger_manager.triggers
    return triggers


_shared = cache(_made)


def _triggers(mission: str) -> list[Trigger]:
    return _shared(mission) if mission in LINES else _made(mission)


def _started(mission: str, camp: Trigger) -> list[Trigger]:
    every = _triggers(mission)
    return [every[each.trigger_id] for each in camp.effects if each.effect_type == EffectId.ACTIVATE_TRIGGER]


def _camps(mission: str) -> list[Trigger]:
    return [each for each in _triggers(mission) if each.name.startswith("you come to what belongs to nobody")]


def _says(mission: str, camp: Trigger) -> Trigger:
    (found,) = (each for each in _started(mission, camp) if each.name.startswith("joined: "))
    return found


@pytest.mark.parametrize("mission", MISSIONS)
def test_each_hand_over_says_its_line_in_the_middle_of_the_screen(mission: str) -> None:
    said = list[str]()
    for camp in _camps(mission):
        line = _says(mission, camp)
        assert not line.enabled
        assert not line.looping
        (shown,) = line.effects
        assert (shown.effect_type, shown.source_player) == (EffectId.DISPLAY_INSTRUCTIONS, 1)
        assert (shown.instruction_panel_position, shown.display_time) == (MIDDLE, 10)
        said.append(shown.message)
    assert said == LINES.get(mission, [])


@pytest.mark.parametrize("mission", MISSIONS)
def test_no_line_of_ours_goes_to_the_chat(mission: str) -> None:
    assert not [
        trigger.name
        for trigger in _triggers(mission)
        for effect in trigger.effects
        if effect.effect_type == EffectId.SEND_CHAT
    ]


def _things(mission: str, camp: Trigger) -> set[tuple[str, int, int]]:
    """Give what a camp hands over: the numbers that change hands, and the tiles where buildings are made."""
    units = {
        ("unit", number, 0)
        for effect in camp.effects
        if effect.effect_type == EffectId.CHANGE_OWNERSHIP
        for number in effect.selected_object_ids
    }
    return units | {
        ("tile", effect.location_x, effect.location_y)
        for trigger in _started(mission, camp)
        for effect in trigger.effects
        if effect.effect_type == EffectId.CREATE_OBJECT
    }


@pytest.mark.parametrize("mission", LINES)
def test_it_says_nothing_when_nothing_has_come(mission: str) -> None:
    """A line trigger holds as soon as one thing of the camp is yours, and never otherwise."""
    for camp in _camps(mission):
        line = _says(mission, camp)
        asked = set[tuple[str, int, int]]()
        kinds = [each.condition_type for each in line.conditions]
        assert kinds[1::2] == [ConditionId.OR] * len(kinds[1::2])  # Any one of them is enough, each alone.
        for each in line.conditions[::2]:
            assert each.source_player == 1
            assert each.inverted != 1
            if each.condition_type == ConditionId.CAPTURE_OBJECT:
                asked.add(("unit", each.unit_object, 0))
            else:
                assert each.condition_type == ConditionId.OBJECTS_IN_AREA
                assert (each.object_type, each.area_x1, each.area_y1) == (2, each.area_x2, each.area_y2)
                asked.add(("tile", each.area_x1, each.area_y1))
        assert asked == _things(mission, camp)


@pytest.mark.parametrize("mission", LINES)
def test_a_line_that_did_not_come_at_once_never_comes(mission: str) -> None:
    """Else a House that you build later on such a place would say it."""
    for camp in _camps(mission):
        line = _says(mission, camp)
        (closer,) = (each for each in _started(mission, camp) if each.name.startswith("no more: "))
        (after,) = closer.conditions
        assert (after.condition_type, after.timer) == (ConditionId.TIMER, 3)
        (stops,) = closer.effects
        assert (stops.effect_type, stops.trigger_id) == (EffectId.DEACTIVATE_TRIGGER, line.trigger_id)
