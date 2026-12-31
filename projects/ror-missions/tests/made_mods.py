"""Made-up mods, and an install that builds them in no time."""

from pathlib import Path

import pytest

from ror_missions import install
from ror_missions.campaigns import Mission
from ror_missions.command import main
from ror_missions.screens import Screen, screen_of

HITTITES, EGYPT = "Reign of the Hittites", "Ascent of Egypt"
SOUND = "modes/drs/sounds/canticle_one.wem"
BUILT = ["info.json", SOUND, "modes/campaign/one.json"]


def stand_in(monkeypatch: pytest.MonkeyPatch) -> None:
    """Take this PC and our own list out: no game runs, the named folder holds all, and one campaign is finished."""

    def as_named(named: Path) -> Path:
        return named

    def all_there(_campaign: str, _game: Path) -> None:
        pass

    def one_is_finished(campaign: str) -> Screen:
        return {**screen_of(campaign), "finished": campaign == "reign-of-the-hittites"}

    monkeypatch.setattr(install, "live_campaigns", list)  # A test of published campaigns brings its own list.
    monkeypatch.setattr(install, "screen_of", one_is_finished)
    monkeypatch.setattr(install, "game_runs", lambda: False)
    monkeypatch.setattr(install, "find_game", as_named)
    monkeypatch.setattr(install, "check", all_there)


def built_from(monkeypatch: pytest.MonkeyPatch, content: str) -> None:
    def inputs(titles: list[str], _game: Path) -> list[str]:
        return [content] * len(titles)

    monkeypatch.setattr(install, "inputs_of", inputs)


def write(mod: Path, files: list[str], content: str) -> None:
    for name in files:
        (mod / name).parent.mkdir(parents=True, exist_ok=True)
        _ = (mod / name).write_text(content, encoding="utf-8")


def build_writes(monkeypatch: pytest.MonkeyPatch, content: str, files: list[str] | None = None) -> None:
    """Let the build make a mod of these files, or of one file that is called like its content."""

    def build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        write(work / "mod" / missions[0].campaign, files or [f"{content}.txt"], content)
        return work / "mod" / missions[0].campaign

    monkeypatch.setattr(install, "build", build)
    built_from(monkeypatch, content)


def run(profile: Path, *more: str) -> int:
    return main(["install", "--game", str(profile.parent), "--profile", str(profile), *more])


def files_of(folder: Path) -> list[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*"))
