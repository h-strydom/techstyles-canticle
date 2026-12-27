"""A Wonder that is only begun. A trigger counts no unfinished building, so the script of its builder tells of it."""

import operator
import re
from collections.abc import Callable

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import campaign_missions, ended, sending

from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.layout import laid_out
from ror_missions.objectives import write
from ror_missions.opponents import script_for
from ror_missions.signals import STEPS
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.maps import built
from scenarios.library import Scenario, Trigger

# The signals of the scripts: the number of the player is added to these.
BEGUN, LOST = 50, 60
BABYLON, GREECE = campaign_missions("voices-of-babylon"), campaign_missions("glory-of-greece")
BUILDERS = [("voices-of-babylon-8", 2), ("glory-of-greece-8", 3), ("glory-of-greece-8", 4)]
ROME = campaign_missions("imperium-romanum")
ORIGINALS = {"voices-of-babylon-8": BABYLON["8"], "glory-of-greece-8": GREECE["8"], "imperium-romanum-5": ROME["5"]}
MODERATE, LATE = 2, 3000  # The level as a script counts it, and a time after every limit.
PASS = 10  # So many seconds the clock of the game moves on from one pass to the next.
CHANGE: dict[str, Callable[[int, int], int]] = {
    **{"=": lambda _, by: by, "+": operator.add, "-": operator.sub, "*": operator.mul},
    **{"/": lambda left, by: left // by, "min": min, "max": max},
}
COMPARE: dict[str, Callable[[int, int], bool]] = {
    **{"==": operator.eq, "!=": operator.ne, ">=": operator.ge},
    **{"<=": operator.le, ">": operator.gt, "<": operator.lt},
}


def _script(mission: str, number: int) -> str:
    return script_for(ORIGINALS[mission], mission, number)


def _lines(part: str) -> list[list[str]]:
    return [str(found[1]).split() for found in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


class _Stand:
    """The rules of one script, run in order, as the game does. A goal begins with -1, and a search fills four."""

    def __init__(self, text: str, warships: int) -> None:
        plain = "\n".join(line.partition(";")[0] for line in text.splitlines())
        self.names: dict[str, int] = {
            str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (\S+) (-?\d+)\)", plain)
        }
        self.rules: list[tuple[list[list[str]], list[list[str]]]] = [
            (_lines(facts), _lines(actions))
            for facts, _, actions in (rule.partition("=>") for rule in plain.split("(defrule")[1:])
        ]
        self.units: dict[str, int] = {"922": warships}  # The class of the warships.
        self.goals: dict[int, int] = {}
        self.gone: set[int] = set()
        self.found: tuple[int, int] = (0, 0)
        self.wonders: int = 0
        self.clock: int = LATE
        self.done: list[str] = []  # What it did in this pass that the tests look for.

    def value(self, word: str) -> int:
        return self.names[word] if word in self.names else int(word)

    def goal(self, word: str) -> int:
        return self.goals.get(self.value(word), -1)

    def holds(self, fact: list[str]) -> bool:
        match fact:
            case ["true"] | ["can-build", "276"] | ["up-pending-objects", "c:", "276", *_]:
                return True
            case ["difficulty", how, level]:
                return COMPARE[how](MODERATE, int(level))
            case ["goal", name, wanted]:
                return self.goal(name) == self.value(wanted)
            case ["up-compare-goal", name, how, other]:
                if how.startswith("g:"):
                    return COMPARE[how[2:]](self.goal(name), self.goal(other))
                return COMPARE[how.removeprefix("c:")](self.goal(name), self.value(other))
            case _:
                return False  # Whatever else it waits for does not happen here.

    def do(self, action: list[str]) -> None:
        match action:
            case ["set-goal", name, value]:
                self.goals[self.value(name)] = self.value(value)
            case ["up-modify-goal", name, how, other]:
                kind, _, sign = how.partition(":")
                by = self.goal(other) if kind == "g" else self.value(other)
                if sign in CHANGE:
                    self.goals[self.value(name)] = CHANGE[sign](self.goal(name), by)
            case ["up-get-fact", what, kind, name]:
                facts = {"game-time": self.clock, "building-type-count-total": self.wonders if kind == "276" else 0}
                self.goals[self.value(name)] = facts.get(what, 0)
            case ["set-signal", number]:
                self.done.append(number)
            case ["up-build", *rest] | ["build", *rest] if "276" in rest:
                self.done.append("builds")
            case _:
                self.search(action)

    def search(self, action: list[str]) -> None:
        match action:
            case ["up-full-reset-search"]:
                self.found = (0, 0)
            case ["up-find-local", "c:", kind, *_]:
                last = self.units.get(str(self.names.get(kind, kind)), 0)
                self.found = (self.found[0] + last, last)
            case ["up-get-search-state", name]:
                for place, value in enumerate((*self.found, 0, 0)):
                    self.goals[self.value(name) + place] = value
            case _:
                pass

    def turn(self, wonders: int) -> list[str]:
        self.wonders, self.done = wonders, []
        self.clock += PASS
        for place, (facts, actions) in enumerate(self.rules):
            if place not in self.gone and all(self.holds(fact) for fact in facts):
                for action in actions:
                    if action == ["disable-self"]:
                        self.gone.add(place)
                    else:
                        self.do(action)
        return self.done


def _run(text: str, wonders: list[int], warships: int) -> tuple[list[tuple[int, int]], list[int]]:
    """Give the signals with the pass in which they went, and the passes in which he went to build his Wonder."""
    stand = _Stand(text, warships)
    told, builds = list[tuple[int, int]](), list[int]()
    for turn, count in enumerate(wonders):
        for each in stand.turn(count):
            if each == "builds":
                builds.append(turn)
            else:
                told.append((turn, int(each)))
    return told, builds


def _suite_script() -> tuple[str, int]:
    """Give the script of the cell of the suite that builds a Wonder and loses it, and the number of its player."""
    (entry,) = (each for each in ENTRIES if each.name == "Wonder lost half built")
    players = built([entry]).scenario.player_manager.players
    ((number, text),) = (
        (place, player.ai_script)
        for place, player in enumerate(players)
        if player.ai_script and "gl-wonder-state" in player.ai_script
    )
    return text, number


SCRIPTS = [*BUILDERS, ("imperium-romanum-5", 2), ("suite", 0)]


@pytest.mark.parametrize("warships", [0, 1, 19])
@pytest.mark.parametrize(("mission", "number"), SCRIPTS)
def test_his_script_tells_when_his_wonder_is_begun_and_when_it_is_lost(
    mission: str, number: int, warships: int
) -> None:
    text, number = _suite_script() if mission == "suite" else (_script(mission, number), number)
    told, _ = _run(text, [0, 0, 0, 1, 1, 0, 0, 1, 0, 0], warships)
    assert [each for each in told if each[1] < STEPS] == [(4, BEGUN + number), (5, LOST + number)]
    assert not [each for each in _run(text, [0] * 10, warships)[0] if each[1] < STEPS]  # Never begun, never lost.


@pytest.mark.parametrize(("mission", "number"), SCRIPTS)
def test_an_order_that_is_placed_and_dropped_again_is_no_lost_wonder(mission: str, number: int) -> None:
    """Orders for buildings hang and are reset. Eber-Nari would begin early, and Nineveh would be won at once."""
    text, number = _suite_script() if mission == "suite" else (_script(mission, number), number)
    told, _ = _run(text, [0, 1, 0, 1, 0, 1, 0, 0], 0)
    assert not [each for each in told if each[1] < STEPS]


@pytest.mark.parametrize("warships", [0, 1, 19])
def test_nineveh_begins_one_wonder_and_no_second(warships: int) -> None:
    text = _script("voices-of-babylon-8", 2)
    _, builds = _run(text, [0, 0, 0, 1, 1, 0, 0, 0, 0, 0], warships)
    assert builds == [0, 1, 2]
    assert _run(text, [0] * 10, warships)[1] == list(range(10))


def _signals(trigger: Trigger) -> list[int]:
    return [each.ai_signal for each in trigger.conditions if each.condition_type == ConditionId.AI_SIGNAL]


def test_you_win_when_the_wonder_of_nineveh_is_gone_in_any_way() -> None:
    """A half built one by the signal. A defeated player's script is silent, so triggers watch for that."""
    scenario, _ = ended("voices-of-babylon-8", BABYLON["8"])
    triggers = scenario.trigger_manager.triggers
    won = [each for each in triggers if each.name.startswith("Babylonians (1) wins: ")]
    assert all(each.enabled for each in won)
    kinds = [sorted(ConditionId(one.condition_type).name for one in each.conditions) for each in won]
    assert sorted(kinds) == [["AI_SIGNAL"], ["OWN_FEWER_OBJECTS", "VARIABLE_VALUE"], ["PLAYER_DEFEATED"]]
    (signalled,) = (each for each in won if _signals(each))
    assert _signals(signalled) == [LOST + 2]
    (stood,) = (each for each in won if len(each.conditions) == 2)
    (variable,) = (one.variable for one in stood.conditions if one.condition_type == ConditionId.VARIABLE_VALUE)
    (finished,) = (each for each in triggers if any(one.variable == variable for one in each.effects))
    assert [(one.condition_type, one.source_player) for one in finished.conditions] == [(ConditionId.OWN_OBJECTS, 2)]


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


def _waiting() -> list[tuple[str, int]]:
    """Give those of the builders whose script waits for its Wonder with `wonder.per`."""
    return [each for each in SCRIPTS[:-1] if "gl-wonder-told" in _script(*each)]


@pytest.mark.parametrize(("mission", "number"), _waiting())
def test_a_dropped_order_is_given_again_and_a_lost_wonder_is_not_built_twice(mission: str, number: int) -> None:
    """The order for the Wonder waits, and is dropped after 30 seconds. Before, he never tried again."""
    text = _script(mission, number)
    assert _run(text, [0, 0, 1, 0, 0, 0], 0)[1] == [0, 1, 3, 4, 5]
    assert _run(text, [0, 1, 1, 0, 0, 0], 0)[1] == [0]
