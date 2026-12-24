from pathlib import Path

import pytest

from scenarios.library import blank, saved


@pytest.fixture(scope="session")
def base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A small scenario without triggers. The library makes it, so nothing of the game is in it."""
    scenario = blank()
    scenario.map_manager.map_size = 10
    path = tmp_path_factory.mktemp("base") / "base.aoe2scenario"
    saved(scenario, path)
    return path
