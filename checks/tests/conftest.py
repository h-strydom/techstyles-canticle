"""The clean repository, and a clean environment."""

import os
from pathlib import Path

import pytest

from repo import Repo, clean_repo


@pytest.fixture(autouse=True)
def _no_git_settings_from_outside(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Git tells its hooks which repository they work for. The examples are other repositories."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    empty = tmp_path_factory.mktemp("settings") / "gitconfig"
    empty.touch()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    """Give a new repository that breaks nothing."""
    return clean_repo(tmp_path / "repository")
