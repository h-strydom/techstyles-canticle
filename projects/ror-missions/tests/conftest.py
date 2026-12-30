from pathlib import Path

import pytest
from made_mods import build_writes, stand_in
from made_up import Invented, Person, install, mission_file

from ror_missions import command, layout, opponents

NOWHERE = (0.0, 0.0, 0.0, 0.0)


@pytest.fixture
def raid() -> Invented:
    """Two players. The human must bring a chest of the other to an area, and defeat him."""
    you = Person("Tribe", human=True, enemies=(2,), off=(13, 15), objects=[(1, 125, 1.5, 2.5)])
    you.wishes = [(4, 0, -1, (1, 2, 3, 4), 0, 0, 5, -1), (10, 0, 2, NOWHERE, 0, 0, -1, -1)]
    guards = [(10 + number, 117, float(number), 7.0) for number in range(9)]
    other = Person("Ōkuni", civilization=3, age=2, enemies=(1,), objects=[(5, 108, 6.5, 6.5), *guards])
    other.wishes = [(2, 0, 1, NOWHERE, 0, 0, -1, 1), (6, 0, 0, NOWHERE, 3, 2000, -1, -1)]
    return Invented([you, other], neutral=[(3, 59, 4.0, 4.0), (4, 9999, 5.0, 5.0)])


@pytest.fixture
def installation(raid: Invented, tmp_path: Path) -> Path:
    peace = Invented([Person("Alone", human=True, civilization=99, objects=[(1, 9999, 2, 2)])], mode=0)
    first, second = mission_file(raid), mission_file(peace)
    return install(tmp_path / "game", {"10 The Late Raids": [second], "2 The Raids": [first, second]})


@pytest.fixture
def profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A folder of a player with one mod of somebody else, and an install whose build is made up."""
    stand_in(monkeypatch)
    build_writes(monkeypatch, "first")
    folder = tmp_path / "Age of Empires 2 DE" / "111"
    (folder / "mods" / "local" / "Somebody else's").mkdir(parents=True)
    _ = (folder / "mods" / "local" / "Somebody else's" / "info.json").write_text("theirs", encoding="utf-8")
    return folder


@pytest.fixture(autouse=True)
def no_news(monkeypatch: pytest.MonkeyPatch) -> None:
    """What is new in the changelog has tests of its own, and it would remember a made-up take in our own copy."""
    monkeypatch.setattr(layout, "version", str)  # The number grows with each commit.
    monkeypatch.setattr(command, "news", list[str])
    monkeypatch.setattr(command, "remember_installed", str)
    monkeypatch.setattr(command, "still_installed", str)


@pytest.fixture
def unapproved(monkeypatch: pytest.MonkeyPatch) -> None:
    """No mission is approved, so that what was built since then is in its script."""
    monkeypatch.setattr(opponents, "approved", dict)
