"""Reads the script of Nineveh: the Wonder that it begins at once, its town, and the ships that it replaces."""

import re

import pytest
from mission_reading import campaign_missions, ended, rules

from ror_missions.army_defaults import with_army
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, Settings, all_settings, numbers, rome_id

NINEVEH = "voices-of-babylon-8"
STANDING = 12  # Its Triremes and War Galleys at the start.
WONDER = 276
LEVEL_RULES = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}


def _script() -> str:
    return script_for(campaign_missions("voices-of-babylon")["8"], NINEVEH, 2)


def _his() -> Settings:
    return all_settings()[NINEVEH]["2"]


def _on(level: str, name: str) -> int:
    (rule,) = (each for each in rules(_script()) if LEVEL_RULES[level] in each and "gl-wanted-1 " in each)
    (found,) = (str(each[1]) for each in re.finditer(rf"set-goal {name} (\d+)", rule))
    return int(found)


def test_nineveh_begins_its_wonder_at_once_and_on_no_minute() -> None:
    """The owner saw two villagers go to the Wonder from the start. Nobody saves up for it."""
    text = _script()
    assert "(set-goal gl-monument-x 97)" in text
    assert "(set-goal gl-monument-y 32)" in text
    assert "gl-monument-at" not in text
    (builds,) = (rule for rule in rules(text) if f"up-build 3 0 c: {WONDER}" in rule)
    conditions = builds.partition("=>")[0]
    assert "gl-time" not in conditions
    assert "(up-compare-goal gl-wonders < 1)" in conditions


def test_two_build_the_wonder_and_the_town_goes_on_beside_it() -> None:
    """A cap of two on all builders would have stopped every House and Farm for as long as the Wonder takes."""
    text = _script()
    assert f"(up-assign-builders c: {WONDER} c: 2)" in text
    assert "(set-strategic-number sn-cap-civilian-builders 2)" not in text
    scenario, _ = ended(NINEVEH, campaign_missions("voices-of-babylon")["8"])
    (gift,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("first villagers"))
    assert [(each.source_player, each.quantity) for each in gift.effects] == [(2, 200)]


def test_no_wood_is_kept_for_the_wonder() -> None:
    assert "wood-amount" not in _script()


def test_nineveh_has_the_economy_of_a_general_town() -> None:
    assert numbers("moderate", _his())["gl-villagers-wanted"] == 16
    food, wood, gold, _ = _his().get("town", {}).get("gather", [100, 0, 0, 0])
    assert min(food, wood, gold) > 0
    text = _script()
    for name, part in (("food", food), ("wood", wood), ("gold", gold)):
        assert f"(set-strategic-number sn-{name}-gatherer-percentage {part})" in text
    assert f"(build {rome_id('Dock')})" in text  # A sunk Dock is built again.


def test_the_army_of_nineveh_gets_better_as_others_do() -> None:
    player = campaign_missions("voices-of-babylon")["8"].players[1]
    steps = with_army(_his(), player).get("army", [])
    assert any(step.get("researches") for step in steps)


@pytest.mark.parametrize("level", SHARES)
def test_nineveh_only_replaces_the_ships_that_you_sink(level: str) -> None:
    assert f"(train {rome_id('Scout Ship')})" in _script()
    assert _on(level, "gl-wanted-1") == STANDING
