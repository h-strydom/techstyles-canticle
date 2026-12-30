"""An approved mission stays as the owner saw it (4354).

The hashes are those of the scripts of the approved version. Only the owner's word changes them.
"""

import hashlib

import pytest
from mission_reading import MISSIONS

from ror_missions.approved import approved
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings


@pytest.mark.parametrize("mission", approved())
def test_no_script_of_an_approved_mission_has_moved(mission: str) -> None:
    held = approved()[mission]["scripts"]
    assert set(held) == set(all_settings().get(mission, {}))
    original = load(MISSIONS[mission])
    now = {number: hashlib.sha256(script_for(original, mission, int(number)).encode()).hexdigest() for number in held}
    assert now == held
