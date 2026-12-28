"""When Yamato 6 cuts the waves by land off: only while you have no building on the side of the water you start on.

Read from a review on 2026-12-28: to own the empty town across the river ended them for good, also while your start
town stood on the land of the Soga, and one villager shipped across was enough, before the war too.
"""

import re
from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import MISSIONS, ended, rules, sending

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.signals import CUT_OFF, JOINED, signal
from scenarios.library import Trigger

SOGA = "yamato-6"
BUILDING = 2  # The type of objects in a condition.
START_TOWN, FLAG, BY_THE_BRIDGE = (62, 23), (44, 13), (45, 52)
EMPTY_TOWN, FAR_BANK = (77, 87), (53, 85)
FEWER, IN_AREA, OR = ConditionId.OWN_FEWER_OBJECTS, ConditionId.OBJECTS_IN_AREA, ConditionId.OR


@cache
def _trigger(number: int) -> Trigger:
    scenario, _ = ended(SOGA, load(MISSIONS[SOGA]))
    (trigger,) = sending(scenario, number)
    return trigger


def _fires(trigger: Trigger, buildings: list[tuple[int, int]]) -> bool:
    """Say whether the conditions hold for your buildings. An "or" parts the ways in which they can."""
    ways: list[list[bool]] = [[]]
    for condition in trigger.conditions:
        kind = ConditionId(condition.condition_type)
        if kind == OR:
            ways.append([])
            continue
        assert condition.object_type == BUILDING
        assert condition.source_player == 1
        count = sum(
            condition.area_x1 <= x <= condition.area_x2 and condition.area_y1 <= y <= condition.area_y2
            for x, y in buildings
        )
        assert kind in (FEWER, IN_AREA)
        ways[-1].append(count <= condition.quantity if kind == FEWER else count >= condition.quantity)
    return any(all(way) for way in ways)


@pytest.mark.parametrize(
    ("buildings", "cut"),
    [
        ([START_TOWN], False),
        # A town on both sides, also one taken before the war: no condition asks for the war.
        ([START_TOWN, EMPTY_TOWN], False),
        ([BY_THE_BRIDGE, EMPTY_TOWN], False),
        ([EMPTY_TOWN], True),
        ([EMPTY_TOWN, FAR_BANK], True),
        ([FLAG], False),  # A building of yours on the start side, far from the town.
    ],
)
def test_the_way_by_land_is_cut_only_while_you_have_nothing_on_the_start_side(
    buildings: list[tuple[int, int]], cut: bool
) -> None:
    buildings = [(44, 14) if place == FLAG else place for place in buildings]
    assert _fires(_trigger(signal(CUT_OFF, 2)), buildings) == cut
    assert _fires(_trigger(signal(JOINED, 2)), buildings) != cut


def test_your_flag_is_no_building_of_yours_on_the_start_side() -> None:
    """It stands there all the game, and whether the game holds it for a building is not known."""
    assert _fires(_trigger(signal(CUT_OFF, 2)), [FLAG, EMPTY_TOWN])


def test_it_is_told_again_and_again_so_that_it_can_go_back() -> None:
    assert _trigger(signal(CUT_OFF, 2)).looping
    assert _trigger(signal(JOINED, 2)).looping


def _heard(events: list[int]) -> list[tuple[int, int]]:
    """Run the rules about the way by land after each signal. Give the goal and the times the wave went home."""
    script = script_for(load(MISSIONS[SOGA]), SOGA, 2)
    parts = [
        (facts, actions.partition("(defconst")[0]) for facts, _, actions in (r.partition("=>") for r in rules(script))
    ]
    signals = {str(signal(kind, 2)) for kind in (CUT_OFF, JOINED)}
    mine = [
        (facts, actions)
        for facts, actions in parts
        if (found := re.search(r"trigger (\d+)", facts)) and found[1] in signals
    ]
    goal, homes, after = 0, 0, list[tuple[int, int]]()
    for event in events:
        detected = {event}
        for facts, actions in mine:
            asked = re.search(r"event-detected trigger (\d+)", facts)
            wanted = re.search(r"goal gl-cut-off (\d)", facts)
            assert asked
            if int(asked[1]) not in detected or (wanted and int(wanted[1]) != goal):
                continue
            homes += "up-target-point gl-home-x" in actions
            if said := re.search(r"set-goal gl-cut-off (\d)", actions):
                goal = int(said[1])
            if done := re.search(r"acknowledge-event trigger (\d+)", actions):
                detected.discard(int(done[1]))
        assert not detected  # Or it would be heard for ever.
        after.append((goal, homes))
    return after


def test_the_waves_by_land_go_on_again_when_you_are_back() -> None:
    cut, joined = signal(CUT_OFF, 2), signal(JOINED, 2)
    assert _heard([joined, cut, cut, joined, cut]) == [(0, 0), (1, 1), (1, 1), (0, 1), (1, 2)]
