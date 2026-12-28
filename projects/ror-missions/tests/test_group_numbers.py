"""A man keeps the number of his group when the group is made anew without him, so the scripts take it off first.

Seen in the game on 2026-12-28 (tries.md, row 45). The numbers of those who have landed and of those on an errand stay
with the man on purpose. That of those who board comes off when their voyage is over (test_mixed.py).
"""

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

SCRIPTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]


@pytest.mark.parametrize(("mission", "number"), SCRIPTS)
def test_the_number_is_taken_off_before_a_group_is_made_anew(mission: str, number: int) -> None:
    for rule in rules(script_for(load(MISSIONS[mission]), mission, number)):
        anew = rule.find("(up-reset-group c: wave)")
        assert anew < 0 or 0 <= rule.find("(up-modify-group-flag 0 c: wave)") < anew
