"""Who is not in a wave stays at home when it leaves (4330).

Seen 2026-12-29 in Lord of the Euphrates: a wave of 4 left, and about 14 came. The game has soldiers help each other
within 25 tiles, so those at home walked after it.
"""

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

FAR = "(set-strategic-number sn-enemy-sighted-response-distance {})"
# Who attacks on land in waves of his own, and neither guards a thing nor keeps a number of his own.
WALKING = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if (attack := his.get("attack", {})).get("size")
    and attack.get("how", "") == ""
    and "follows" not in attack
    and not attack.get("within")
    and "helps" not in his
]


@pytest.mark.parametrize(("mission", "number"), WALKING)
def test_those_at_home_do_not_walk_after_a_wave(mission: str, number: int) -> None:
    mine = [r.partition("(defconst")[0] for r in rules(script_for(load(MISSIONS[mission]), mission, number))]
    picks = [r for r in mine if "(up-create-group 0 0 c: wave)" in r]
    assert picks
    assert all("(set-goal gl-stay 1)" in r for r in picks)
    (leaves,) = (r for r in mine if "(goal gl-stay 1)" in r)
    assert FAR.format(12) in leaves
    (over,) = (r for r in mine if "(goal gl-stay 2)" in r)
    assert "(town-under-attack)" in over  # Attacked at home, all fight as before.
    assert "(up-compare-goal gl-time g:>= gl-stay-until)" in over
    assert FAR.format(25) in over
    assert mine.index(leaves) < mine.index(picks[0])  # The number holds before they have their orders.
