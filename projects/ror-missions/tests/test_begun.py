"""A Wonder that is only begun. A trigger counts no unfinished building, so the script of its builder tells of it."""

import operator
import re
from collections.abc import Callable

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import campaign_missions, ended, rules, sending

from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.layout import laid_out
from ror_missions.objectives import write
from ror_missions.opponents import script_for
from scenarios.library import Scenario, Trigger

# The signals of the scripts: the number of the player is added to these.
BEGUN, LOST = 50, 60
BABYLON, GREECE = campaign_missions("voices-of-babylon"), campaign_missions("glory-of-greece")
BUILDERS = [("voices-of-babylon-8", 2), ("glory-of-greece-8", 3), ("glory-of-greece-8", 4)]
ORIGINALS = {"voices-of-babylon-8": BABYLON["8"], "glory-of-greece-8": GREECE["8"]}
COMPARE: dict[str, Callable[[int, int], bool]] = {
    **{"==": operator.eq, "!=": operator.ne, ">=": operator.ge},
    **{"<=": operator.le, ">": operator.gt, "<": operator.lt},
}


def _script(mission: str, number: int) -> str:
    return script_for(ORIGINALS[mission], mission, number)


def _lines(part: str) -> list[str]:
    return [str(found[1]) for found in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


def _told(text: str, wonders: list[int]) -> list[tuple[int, int]]:
    """Run the rules that watch the Wonder, once for each count. Give the signals, with the pass in which they went."""
    found = [
        (_lines(facts), _lines(actions))
        for facts, _, actions in (rule.partition("=>") for rule in rules(text))
        if "set-signal" in actions or "up-get-fact building-type-count-total" in actions
    ]
    goals, told, done = dict[str, int](), list[tuple[int, int]](), set[int]()
    for turn, count in enumerate(wonders):
        goals["gl-wonders"] = count
        for place, (facts, actions) in enumerate(found):
            words = [fact.split() for fact in facts]
            holds = all(
                word[0] == "true"
                or (word[0] == "goal" and goals.get(word[1], 0) == int(word[2]))
                or (word[0] == "up-compare-goal" and COMPARE[word[2]](goals.get(word[1], -1), int(word[3])))
                for word in words
            )
            if place in done or not holds:
                continue
            for word in (action.split() for action in actions):
                match word[0]:
                    case "set-goal":
                        goals[word[1]] = int(word[2])
                    case "set-signal":
                        told.append((turn, int(word[1])))
                    case "disable-self":
                        done.add(place)
                    case _:
                        pass
    return told


@pytest.mark.parametrize(("mission", "number"), BUILDERS)
def test_his_script_tells_when_his_wonder_is_begun_and_when_it_is_lost(mission: str, number: int) -> None:
    text = _script(mission, number)
    assert _told(text, [0, 0, 1, 1, 0, 0, 1, 0]) == [(2, BEGUN + number), (4, LOST + number)]
    assert not _told(text, [0, 0, 0])  # Who never began one has lost none.


def test_nineveh_begins_no_second_wonder() -> None:
    builds = [rule for rule in rules(_script("voices-of-babylon-8", 2)) if "up-build 3 0 c: 276" in rule]
    assert builds
    assert all("(goal gl-wonder-state 0)" in rule.partition("=>")[0] for rule in builds)


def _signals(trigger: Trigger) -> list[int]:
    return [each.ai_signal for each in trigger.conditions if each.condition_type == ConditionId.AI_SIGNAL]


def test_you_win_when_the_unfinished_wonder_of_nineveh_is_destroyed() -> None:
    scenario, _ = ended("voices-of-babylon-8", BABYLON["8"])
    (won,) = (each for each in scenario.trigger_manager.triggers if each.name.startswith("Babylonians (1) wins: "))
    assert won.enabled
    assert _signals(won) == [LOST + 2]
    assert len(won.conditions) == 1


def test_eber_nari_hears_that_the_half_built_persian_wonder_fell() -> None:
    scenario, _ = ended("glory-of-greece-8", GREECE["8"])
    heard, beaten = sending(scenario, 23)
    assert heard.enabled
    assert _signals(heard) == [LOST + 4]
    assert [each.source_player for each in beaten.conditions] == [4, 2]  # And Lydia's Wonder is gone.


def _with_objectives() -> Scenario:
    mission = "glory-of-greece-8"
    scenario, ids = laid_out(GREECE["8"], mission)
    reader = end(scenario, GREECE["8"], ids, mission, Comfort())
    write(scenario, reader, GREECE["8"], mission, "Objectives:\n• Defeat them\n• Build a Wonder")
    return scenario


def test_no_wonders_is_not_ticked_while_one_is_being_built() -> None:
    triggers = _with_objectives().trigger_manager.triggers
    watched: dict[int, int] = {}  # For each builder, the variable that is 1 while his Wonder is begun and not lost.
    for number in (3, 4):
        (begun,) = (each for each in triggers if _signals(each) == [BEGUN + number])
        ((variable, value),) = ((each.variable, each.quantity) for each in begun.effects)
        assert value == 1
        ends = [
            each
            for each in triggers
            if any(effect.variable == variable and effect.quantity == 0 for effect in each.effects)
        ]
        assert [_signals(each) for each in ends] == [[LOST + number], []]  # Lost, or he is defeated.
        watched[number] = variable
    looks = [
        {
            (each.variable, each.quantity)
            for each in trigger.conditions
            if each.condition_type == ConditionId.VARIABLE_VALUE
        }
        for trigger in triggers
    ]
    assert any({(variable, 0) for variable in watched.values()} <= look for look in looks)
    for variable in watched.values():  # The tick goes again when one is begun.
        assert any(
            each.variable == variable and each.inverted == 1
            for trigger in triggers
            if not trigger.enabled
            for each in trigger.conditions
        )
