"""Plays the triggers of the Wonders second by second: a counter, a winner and the sight that is left.

Only what these triggers use is played. A wait goes on from where it was when its trigger is switched off and on again
(tries.md, "time begins again").
"""

from dataclasses import dataclass, field

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from scenarios.library import Scenario, Trigger, blank

LYDIA, EBER_NARI, PERSIA = 2, 3, 4
LYDIAS_PLACE = (136, 58)
SET = 1  # The operation on a variable. The other one here adds.


def _greece() -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "glory-of-greece-8")
    original, scenario = load(mission), blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, "glory-of-greece-8", switched_on())
    return scenario


@dataclass
class _Game:
    scenario: Scenario
    wonders: dict[int, tuple[int, int]] = field(default_factory=dict[int, tuple[int, int]])
    revealers: list[tuple[int, int]] = field(default_factory=list[tuple[int, int]])
    counters: dict[int, tuple[str, int]] = field(default_factory=dict[int, tuple[str, int]])
    winner: int = 0
    second: int = 0
    _all: list[Trigger] = field(init=False)
    _on: set[int] = field(init=False)
    _waited: dict[int, int] = field(init=False)
    _values: dict[int, int] = field(init=False)

    def __post_init__(self) -> None:
        self._all = list(self.scenario.trigger_manager.triggers)
        by_id = {each.trigger_id: each for each in self._all}
        waiting = [each for each in self._all if each.name.endswith((") holds a Wonder", "a Wonder for 2000 years"))]
        played = {each.trigger_id for each in waiting}
        while waiting:
            for effect in waiting.pop().effects:
                if effect.effect_type == EffectId.ACTIVATE_TRIGGER and effect.trigger_id not in played:
                    played.add(effect.trigger_id)
                    waiting.append(by_id[effect.trigger_id])
        self._all = [each for each in self._all if each.trigger_id in played]
        self._on = {each.trigger_id for each in self._all if each.enabled}
        self._waited = {}
        self._values = {}

    def left(self, who: str) -> int:
        """Give the seconds that his counter shows."""
        (found,) = (left for says, left in self.counters.values() if who in says)
        return found

    def until(self, second: int) -> None:
        while self.second < second and not self.winner:
            self._tick()

    def _tick(self) -> None:
        self.second += 1
        self.counters = {number: (says, max(0, left - 1)) for number, (says, left) in self.counters.items()}
        for number in self._on:
            self._waited[number] = self._waited.get(number, 0) + 1
        for trigger in self._all:
            if trigger.trigger_id in self._on and self._holds(trigger) and not self.winner:
                self._waited[trigger.trigger_id] = 0
                if not trigger.looping:
                    self._on.discard(trigger.trigger_id)
                self._do(trigger)

    def _holds(self, trigger: Trigger) -> bool:
        for each in trigger.conditions:
            if each.condition_type == ConditionId.TIMER:
                true = self._waited.get(trigger.trigger_id, 0) >= each.timer
            elif each.condition_type == ConditionId.VARIABLE_VALUE:
                true = self._values.get(each.variable, 0) >= each.quantity
            else:
                assert each.condition_type == ConditionId.OBJECTS_IN_AREA, trigger.name
                x, y = self.wonders.get(each.source_player, (-1, -1))
                true = (each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2) != (each.inverted == 1)
            if not true:
                return False
        return True

    def _do(self, trigger: Trigger) -> None:
        for each in trigger.effects:
            match each.effect_type:
                case EffectId.ACTIVATE_TRIGGER:
                    self._on.add(each.trigger_id)
                case EffectId.DEACTIVATE_TRIGGER:
                    self._on.discard(each.trigger_id)
                case EffectId.CHANGE_VARIABLE:
                    before = 0 if each.operation == SET else self._values.get(each.variable, 0)
                    self._values[each.variable] = before + int(each.quantity)
                case EffectId.DISPLAY_TIMER:
                    self.counters[each.timer] = each.message, each.display_time
                case EffectId.CLEAR_TIMER:
                    _ = self.counters.pop(each.timer, None)
                case EffectId.CREATE_OBJECT:
                    self.revealers.append((each.location_x, each.location_y))
                case EffectId.REMOVE_OBJECT:
                    self.revealers = [
                        (x, y)
                        for x, y in self.revealers
                        if not (each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2)
                    ]
                case EffectId.DECLARE_VICTORY:
                    self.winner = each.source_player
                case _:
                    assert each.effect_type == EffectId.DISPLAY_INSTRUCTIONS, trigger.name


def _sight_of(player: int, spot: tuple[int, int]) -> set[tuple[int, int]]:
    """Give the revealers of a Wonder that stands alone."""
    game = _Game(_greece())
    game.wonders[player] = spot
    game.until(20)
    return set(game.revealers)


def test_a_wonder_that_is_built_again_wins_when_its_counter_is_at_0() -> None:
    game = _Game(_greece())
    game.wonders[PERSIA] = (171, 140)
    game.until(105)  # Half way through a step of the count.
    del game.wonders[PERSIA]
    game.until(120)
    assert game.counters == {}
    game.wonders[PERSIA] = (171, 140)
    game.until(122)
    assert game.left("Persian Army") >= 998
    game.until(3000)
    assert game.winner == PERSIA
    assert game.left("Persian Army") == 0


def test_two_wonders_at_once_each_count_and_the_first_wins() -> None:
    game = _Game(_greece())
    game.wonders[LYDIA] = LYDIAS_PLACE
    game.until(100)
    game.wonders[PERSIA] = (171, 140)
    game.until(200)
    assert 795 <= game.left("Lydia") <= 805
    assert game.left("Persian Army") - game.left("Lydia") in range(90, 111)
    assert set(game.revealers) >= _sight_of(LYDIA, LYDIAS_PLACE) | _sight_of(PERSIA, (171, 140))
    game.until(3000)
    assert game.winner == LYDIA
    assert game.second <= 1002
    assert game.left("Lydia") == 0


def test_you_keep_the_sight_of_a_wonder_when_one_beside_it_falls() -> None:
    near = [  # The first to fall, and the one that stays.
        ((LYDIA, LYDIAS_PLACE), (PERSIA, (146, 58))),  # A known place beside a searched one.
        ((PERSIA, (146, 58)), (LYDIA, LYDIAS_PLACE)),
        ((PERSIA, (100, 100)), (EBER_NARI, (110, 100))),  # Both searched.
        ((EBER_NARI, (105, 105)), (PERSIA, (103, 103))),  # In one square.
    ]
    for (first, at), (second, stays) in near:
        game = _Game(_greece())
        game.wonders = {first: at, second: stays}
        game.until(50)
        del game.wonders[first]
        game.until(60)
        assert set(game.revealers) >= _sight_of(second, stays), (first, second)
        assert len(game.counters) == 1
        del game.wonders[second]
        game.until(70)
        assert (game.revealers, game.counters) == ([], {}), (first, second)
        game.until(1100)
        assert game.winner == 0
