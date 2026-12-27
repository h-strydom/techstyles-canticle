import json
import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from game_table import PLAN, Table, commit
from invented_game import Course, learn_all

from matches.pictures import References


@pytest.fixture(autouse=True)
def _no_git_settings_from_outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Git tells its hooks which repository they work for. Without this, the tests would write into that one."""
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    # The settings of the person who runs the tests stay out too.
    empty = tmp_path / "gitconfig"
    empty.touch()
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture(scope="session")
def references(tmp_path_factory: pytest.TempPathFactory) -> References:
    made = References(tmp_path_factory.mktemp("references"))
    learn_all(made)
    return made


@pytest.fixture
def make_batch(tmp_path: Path) -> Callable[..., Path]:
    """Commits a batch with its plan in a repository of its own. A value of None leaves the name out."""

    def make(plan: str = PLAN, own: dict[str, str] | None = None, **changes: object) -> Path:
        repository = tmp_path / "repository"
        folder = repository / "research/experiments/EXP-20260101-01-test"
        if not folder.exists():
            folder.mkdir(parents=True)
            _ = subprocess.run(["git", "init", "-q", str(repository)], check=True)
        content: dict[str, object] = {
            "matches": 1,
            "map": "Arabia",
            "players": [{"ai": "AI", "civilization": "Britons"}, {"ai": "AI (CD version)", "civilization": "Celts"}],
            "difficulty": "Extreme",
            "speed": 8,
            "time_limit": 900,
        } | changes
        # As in the real repository, whose files have the same line ends on Windows.
        _ = (folder / "plan.md").write_text(plan, encoding="utf-8", newline="\n")
        for name, text in (own or {}).items():
            file = repository / name
            file.parent.mkdir(parents=True, exist_ok=True)
            _ = file.write_text(text, encoding="utf-8", newline="\n")
        path = folder / "batch.json"
        _ = path.write_text(json.dumps({name: value for name, value in content.items() if value is not None}))
        commit(repository)
        return path

    return make


@pytest.fixture
def table(make_batch: Callable[..., Path], tmp_path: Path, references: References) -> Callable[..., Table]:
    def make(*courses: Course, **changes: object) -> Table:
        return Table(make_batch(**changes), tmp_path / "store", references, *courses)

    return make
