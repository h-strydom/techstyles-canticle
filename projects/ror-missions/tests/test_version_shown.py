"""The owner has to know which version he plays, so that a report names the right one."""

from functools import partial
from pathlib import Path

import pytest

from ror_missions import inputs, layout
from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import convert, short_name
from ror_missions.original_files import kept_texts
from scenarios.library import Scenario, opened


def _made(folder: Path) -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "ascent-of-egypt-1")
    return opened(convert(mission, folder, switched_on(), kept_texts(KEPT)))


def test_a_mission_says_its_version_at_the_start_and_in_the_hints(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(layout, "version", lambda: "485")
    made = _made(tmp_path)
    (shown,) = (each for each in made.trigger_manager.triggers if each.name == "Says the version")
    assert [(each.message, each.source_player) for each in shown.effects] == [("Version 485", 1)]
    assert not shown.looping
    assert shown.conditions[0].timer > 20  # The first message about a Wonder stands for 20 seconds in the same place.
    assert made.message_manager.hints.splitlines()[-1] == "Version 485"


def test_a_copy_without_git_says_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(layout, "version", lambda: None)
    made = _made(tmp_path)
    assert "ersion" not in made.message_manager.hints
    assert not [each for each in made.trigger_manager.triggers if each.name == "Says the version"]


def test_a_new_version_is_built_again(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:

    def nothing(_title: str, _game: Path) -> list[Path]:
        return []

    monkeypatch.setattr(inputs, "game_files", nothing)
    sums = set[str]()
    for number in ("485", "486"):
        monkeypatch.setattr(inputs, "version", partial(str, number))
        sums.update(inputs.inputs_of(["Ascent of Egypt"], tmp_path))
    assert len(sums) == 2
