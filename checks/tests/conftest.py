"""The clean repository, and a clean environment."""

import os
import shutil
from pathlib import Path

import pytest

from invented import add_records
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


def _copy(name: str, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> Repo:
    """Copy a clean repository that is made once, because starting git often is slow on Windows."""
    original = tmp_path_factory.getbasetemp() / name
    if not original.exists():
        made = clean_repo(original)
        if name == "records":
            add_records(made)
    return Repo(shutil.copytree(original, tmp_path / "repository"))


@pytest.fixture
def repo(tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> Repo:
    """Give a new repository that breaks nothing."""
    return _copy("clean", tmp_path, tmp_path_factory)


@pytest.fixture
def records(tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> Repo:
    """Give a new repository that breaks nothing and has research records."""
    return _copy("records", tmp_path, tmp_path_factory)
