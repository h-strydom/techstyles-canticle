"""Holy Man, read from the built file: you have one Priest, and a Priest cannot convert an ally."""

from functools import cache
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from war_playing import Moment, declares, wars

from ror_missions.changes import ALLY
from ror_missions.comfort import switched_on
from ror_missions.conversion import new_object
from ror_missions.goals import ENEMY
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, short_name
from ror_missions.names import object_name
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


def test_whatever_a_town_has_at_the_start_begins_its_war_when_you_take_it(tmp_path: Path) -> None:
    written, triggers = _built(tmp_path)
    for town in TOWNS:
        taking = {
            condition.unit_object
            for trigger in triggers
            if (town, YOU) in declares(trigger) and (YOU, town) in declares(trigger)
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
        if any(c.condition_type == ConditionId.AI_SIGNAL for c in each.conditions) and declares(each)
    )
    assert declares(turns) == {(YOU, 2), (2, YOU)}


INFANTRY, VILLAGERS = 6, 4  # The classes of the game.


def _stances(written: Written) -> dict[tuple[int, int], int]:
    players = range(1, len(written.players) + 1)
    return {(a, b): written.players[a - 1].stances[b - 1] for a in players for b in players if a != b}


def _home(written: Written, town: int) -> tuple[float, float]:
    theirs = [each for each in written.objects if each.owner == town]
    return sum(each.x for each in theirs) / len(theirs), sum(each.y for each in theirs) / len(theirs)


def test_no_war_begins_by_itself(tmp_path: Path) -> None:
    written, triggers = _built(tmp_path)
    assert wars(triggers, Moment(_stances(written))) == set()


@pytest.mark.parametrize("town", TOWNS)
def test_your_first_man_at_a_town_begins_the_war_with_that_town(town: int, tmp_path: Path) -> None:
    written, triggers = _built(tmp_path)
    here = Moment(_stances(written), men=[(*_home(written, town), VILLAGERS)])
    assert wars(triggers, here) == {town}


@pytest.mark.parametrize("town", TOWNS)
def test_setting_a_town_to_enemy_begins_its_war_alone(town: int, tmp_path: Path) -> None:
    written, triggers = _built(tmp_path)
    assert wars(triggers, Moment({**_stances(written), (YOU, town): ENEMY})) == {town}


def test_an_axeman_of_the_sumerians_converted_in_the_east_begins_their_war_alone(tmp_path: Path) -> None:
    path = convert(HOLY_MAN, tmp_path, switched_on(), {})
    scenario = opened(path)
    (axeman,) = {each.kind for each in load(HOLY_MAN).players[1].objects if object_name(each.kind) == "Axeman"}
    his = next(each for each in scenario.unit_manager.units[2] if each.unit_const == new_object(axeman))
    written = read_written(path)
    there = Moment(_stances(written), taken={his.reference_id}, men=[(*_home(written, 3), INFANTRY)])
    assert wars(tuple(cast("list[Trigger]", scenario.trigger_manager.triggers)), there) == {2}
