"""The build takes a flag for the one who waits under it, and loses nobody (compare.py, #4321)."""

from pathlib import Path

import pytest
from test_captives import DANGER

from ror_missions.comfort import Comfort
from ror_missions.converted import converted
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import short_name


@pytest.mark.parametrize("mission", DANGER)
def test_the_written_mission_loses_nobody(mission: str, tmp_path: Path) -> None:
    """The build compares what it wrote with the original, and refuses what is missing."""
    (asked,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    assert converted(asked, tmp_path, Comfort(), {})
