"""A made-up home folder with a player, and an install whose build takes no time. No test sees a real game."""

from pathlib import Path

import pytest

from canticle import campaigns, status
from ror_missions import command, install
from ror_missions.campaigns import Mission
from ror_missions.live import Live
from userfolder import command as userfolder_command

# Made up, so that publishing a campaign changes no test.
PUBLISHED = Live("reign-of-the-hittites", 616710, "Reign of the Hittites", "hittites", "https://example.invalid/1")


def _build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
    mod = work / "mod" / missions[0].campaign
    (mod / "modes").mkdir(parents=True)
    _ = (mod / "info.json").write_text("{}", encoding="utf-8")
    return mod


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[bool]:
    """Set its one entry to True to have the game run."""
    state = [False]
    for module in (install, userfolder_command, status):
        monkeypatch.setattr(module, "game_runs", lambda: state[0])
    return state


@pytest.fixture
def profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runs: list[bool]) -> Path:
    assert runs == [False]
    home = tmp_path / "Some Player"
    folder = home / "Games" / "Age of Empires 2 DE" / "111"
    folder.mkdir(parents=True)
    for name in ("HOME", "USERPROFILE"):  # What the home folder is, on Linux and on Windows.
        monkeypatch.setenv(name, str(home))

    def found(named: Path | None) -> Path:
        return named or tmp_path / "game"

    def inputs(titles: list[str], _game: Path) -> list[str]:
        return ["made up"] * len(titles)

    def fine(_campaign: str, _game: Path) -> None:
        pass

    for module in (install, campaigns):
        monkeypatch.setattr(module, "live_campaigns", lambda: [PUBLISHED])

    def here(words: list[str]) -> int:
        """Run the installer in this process, where its stand-ins are."""
        return command.main(words[words.index("ror_missions") + 1 :])

    monkeypatch.setattr(campaigns, "_waited", here)
    monkeypatch.setattr(install, "find_game", found)
    monkeypatch.setattr(install, "inputs_of", inputs)
    monkeypatch.setattr(install, "check", fine)
    monkeypatch.setattr(install, "build", _build)
    monkeypatch.setattr(install, "version", lambda: "812")

    def no_question(question: str) -> str:
        raise AssertionError(f"asked: {question}")

    monkeypatch.setattr("builtins.input", no_question)
    return folder
