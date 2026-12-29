"""Holy Man, read from the built file: you have one Priest, and a Priest cannot convert an ally."""

from functools import cache
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.changes import ALLY
from ror_missions.comfort import switched_on
from ror_missions.goals import ENEMY
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import convert, short_name
from ror_missions.seeing import PRIEST_GROUP
from ror_missions.written import Written, read_written
from scenarios.library import Trigger, opened

(HOLY_MAN,) = (each for each in all_missions(KEPT) if short_name(each) == "voices-of-babylon-1")
YOU, TOWNS = 1, (2, 3)


@cache
def _built(folder: Path) -> tuple[Written, tuple[Trigger, ...]]:
    path = convert(HOLY_MAN, folder, switched_on(), {})
    scenario = opened(path)  # Keep it: the library forgets a scenario that nobody holds.
    return read_written(path), tuple(cast("list[Trigger]", scenario.trigger_manager.triggers))


def test_you_are_no_ally_of_the_towns_and_they_are_yours(tmp_path: Path) -> None:
    players = _built(tmp_path)[0].players
    for town in TOWNS:
        assert players[YOU - 1].stances[town - 1] != ALLY, "a Priest cannot convert an ally"
        assert players[town - 1].stances[YOU - 1] == ALLY, "the town leaves your lone Priest alone"


def test_no_war_and_no_news_of_war_at_the_start(tmp_path: Path) -> None:
    """A trigger that waits only for "no ally" would be true in the first seconds."""
    written, triggers = _built(tmp_path)
    for trigger in triggers:
        for condition in trigger.conditions:
            if condition.condition_type == ConditionId.DIPLOMACY_STATE and condition.inverted == 1:
                seen = written.players[condition.source_player - 1].stances[condition.target_player - 1]
                assert seen == condition.quantity, f"`{trigger.name}` is true at the start"


def _declares(trigger: Trigger) -> set[tuple[int, int]]:
    return {
        (effect.source_player, effect.target_player)
        for effect in trigger.effects
        if effect.effect_type == EffectId.CHANGE_DIPLOMACY and effect.diplomacy == ENEMY
    }


def test_whatever_a_town_has_at_the_start_begins_its_war_when_you_take_it(tmp_path: Path) -> None:
    written, triggers = _built(tmp_path)
    for town in TOWNS:
        taking = {
            condition.unit_object
            for trigger in triggers
            if (town, YOU) in _declares(trigger) and (YOU, town) in _declares(trigger)
            for condition in trigger.conditions
            if condition.condition_type == ConditionId.CAPTURE_OBJECT
        }
        assert len(taking) == sum(each.owner == town for each in written.objects)


def test_your_first_man_begins_one_war_and_your_priest_none(tmp_path: Path) -> None:
    triggers = _built(tmp_path)[1]
    first = [each for each in triggers if each.name.startswith("your first man")]
    assert first
    for trigger in first:
        (condition,) = trigger.conditions
        assert condition.object_group != PRIEST_GROUP
        assert condition.object_group >= 0, "without a class, your Priest would count"
        off = {e.trigger_id for e in trigger.effects if e.effect_type == EffectId.DEACTIVATE_TRIGGER}
        assert off == {each.trigger_id for each in first}


def test_the_sumerians_still_begin_the_war_themselves(tmp_path: Path) -> None:
    triggers = _built(tmp_path)[1]
    (turns,) = (
        each
        for each in triggers
        if any(c.condition_type == ConditionId.AI_SIGNAL for c in each.conditions) and _declares(each)
    )
    assert _declares(turns) == {(YOU, 2), (2, YOU)}
