"""Builds the mod of one campaign. The result carries nothing about this PC, so it can be installed or published."""

import gc
from collections.abc import Callable
from pathlib import Path

from ror_missions.campaigns import Mission
from ror_missions.comfort import switched_on
from ror_missions.converted import converted
from ror_missions.kept import KEPT
from ror_missions.layout import ENDING, short_name
from ror_missions.mod import Campaign, check, make
from ror_missions.original_files import kept_texts


def build(missions: tuple[Mission, ...], game: Path, folder: Path, say: Callable[[str], object]) -> Path:
    """Save the scenarios and then the mod under `folder`, and return the folder of the mod.

    `game` is the installed AoE2 DE. `say` gets a line for each mission.
    """
    check(missions[0].campaign, game)
    texts, comfort = kept_texts(KEPT), switched_on()
    scenarios = folder / "scenarios"
    for mission in missions:
        _ = say(converted(mission, scenarios, comfort, texts))
        _ = gc.collect()  # A scenario is millions of objects in circles. Left to itself, a campaign passes 1 GB.
    paths = tuple(scenarios / f"{short_name(mission)}{ENDING}" for mission in missions)
    return make(Campaign(missions[0].campaign, missions, paths), texts, (KEPT, game), folder)
