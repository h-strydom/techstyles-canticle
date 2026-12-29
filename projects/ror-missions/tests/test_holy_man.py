"""Holy Man, read from the built file: you and both towns are enemies from the first second (#4310)."""

from functools import cache
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from script_model.opponents import opponent
from script_model.play import play
from script_model.state import Assumptions

from ror_missions.changes import ALLY
from ror_missions.comfort import switched_on
from ror_missions.goals import ENEMY
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, diplomacy_hint, short_name
from ror_missions.settings import all_settings, presses
from ror_missions.written import Written, read_written
from scenarios.library import Trigger, opened

(HOLY_MAN,) = (each for each in all_missions(KEPT) if short_name(each) == "voices-of-babylon-1")
YOU, TOWNS = 1, (2, 3)


@cache
def _built(folder: Path) -> tuple[Written, tuple[Trigger, ...]]:
    path = convert(HOLY_MAN, folder, switched_on(), {})
    scenario = opened(path)  # Keep it: the library forgets a scenario that nobody holds.
    return read_written(path), tuple(cast("list[Trigger]", scenario.trigger_manager.triggers))


def test_you_and_both_towns_are_enemies_from_the_first_second(tmp_path: Path) -> None:
    """The owner, 2026-12-29: "Babylon 1: start as enemies"."""
    players = _built(tmp_path)[0].players
    for town in TOWNS:
        assert players[YOU - 1].stances[town - 1] == ENEMY
        assert players[town - 1].stances[YOU - 1] == ENEMY


def test_the_towns_stay_allies_of_each_other(tmp_path: Path) -> None:
    players = _built(tmp_path)[0].players
    assert players[TOWNS[0] - 1].stances[TOWNS[1] - 1] == ALLY
    assert players[TOWNS[1] - 1].stances[TOWNS[0] - 1] == ALLY


def test_no_trigger_changes_who_is_at_war_and_no_hint_says_how(tmp_path: Path) -> None:
    triggers = _built(tmp_path)[1]
    assert not [
        each.name for each in triggers for effect in each.effects if effect.effect_type == EffectId.CHANGE_DIPLOMACY
    ]
    assert not diplomacy_hint(load(HOLY_MAN), "voices-of-babylon-1")


@pytest.mark.parametrize(("town", "minute"), [(2, 12), (3, 8)])
def test_the_first_wave_of_a_town_is_counted_from_the_start(town: int, minute: int) -> None:
    """On Moderate. No trigger tells his script anything, and the four Axemen stay at home until his minute."""
    him = opponent(f"voices-of-babylon-1.{town}")
    assert him.numbers("moderate")["gl-first"] == minute * 60
    left = play(him, "moderate", Assumptions(), told=False, end=minute * 60 + 60).left
    assert all(each.second >= minute * 60 for each in left)
    if town == TOWNS[0]:  # The other one has nobody to send before his Barracks and more.
        assert left


def test_the_sumerians_keep_the_pauses_and_sizes_of_their_sheet_on_hard() -> None:
    """Becoming your enemy from the start changes when they may fight, and not how hard they press."""
    assert not presses(all_settings()["voices-of-babylon-1"]["2"])
