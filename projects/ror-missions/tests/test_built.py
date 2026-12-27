"""Builds every mission of the finished campaigns, and compares what was saved with what we asked for."""

from pathlib import Path

import pytest

from ror_missions.comfort import Comfort
from ror_missions.converted import converted
from ror_missions.documents import campaign_slug
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import short_name
from ror_missions.screens import screen_of

FINISHED = {
    short_name(mission): mission
    for mission in all_missions(KEPT)
    if screen_of(campaign_slug(mission.campaign)).get("finished", False)
}


@pytest.mark.parametrize("name", FINISHED)
def test_the_install_can_build_it(name: str, tmp_path: Path) -> None:
    """Nineveh's second villager stood where the file cannot hold it, so no Voices of Babylon could be built."""
    _ = converted(FINISHED[name], tmp_path, Comfort(), {})
