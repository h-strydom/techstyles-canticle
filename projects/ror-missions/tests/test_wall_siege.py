"""Whoever may have siege weapons gets them once a wall has been seen, and not before (#4335)."""

import re

import pytest
from mission_reading import MISSIONS

from ror_missions.approved import approved
from ror_missions.army_defaults import with_army
from ror_missions.economy import settle
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, rome_id
from ror_missions.siege import wants_siege

THROWER = rome_id("Stone Thrower")


def _could(mission: str, number: str) -> bool:
    player = load(MISSIONS[mission]).players[int(number) - 1]
    return wants_siege(with_army(settle(player, all_settings()[mission][number]), player), player)


OPPONENTS = [(mission, number) for mission, players in all_settings().items() for number in players]
COULD = [each for each in OPPONENTS if _could(*each)]


def _rules_that_train(text: str) -> list[str]:
    return [rule for rule in text.split("(defrule")[1:] if re.search(rf"\(train {THROWER}\)", rule)]


@pytest.mark.parametrize(("mission", "number"), [each for each in COULD if each[0] not in approved()])
def test_siege_weapons_are_trained_behind_a_wall_alone(mission: str, number: str) -> None:
    text = script_for(load(MISSIONS[mission]), mission, int(number))
    (rule,) = _rules_that_train(text)
    assert "(goal gl-breach-walled 1)" in rule
    assert "(up-find-local c: 913 g: gl-siege)" in text  # His waves take them along.


@pytest.mark.parametrize("mission", approved())
def test_an_approved_mission_lists_who_could_have_had_them_and_gets_none(mission: str) -> None:
    could = [number for held, number in COULD if held == mission]
    assert approved()[mission].get("could_have_siege", []) == could
    for number in could:
        assert not _rules_that_train(script_for(load(MISSIONS[mission]), mission, int(number)))


def test_somebody_could_and_does_not() -> None:
    assert COULD
