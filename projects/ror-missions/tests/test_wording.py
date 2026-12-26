"""Makes the test of formatted text with a small book instead of the game's, and reads its files back."""

import json
from pathlib import Path
from typing import TypedDict, cast

import pytest
from PIL import Image

from ror_missions.book import BOOK
from ror_missions.command import main
from ror_missions.mod import RESOURCES, SOUNDS, WIDGETS
from ror_missions.voices import silence
from ror_missions.wording import forms
from ror_missions.wording.mod import AOE2, TITLE
from scenarios.library import opened


class _Data(TypedDict):
    SlideImageSequence: str
    Slides: list[object]


class _Item(TypedDict):
    Data: _Data


class _Sequence(TypedDict):
    SequenceItems: list[_Item]


class _Inner(TypedDict):
    Text: str
    ChildWidgets: "list[_Widget]"


class _Widget(TypedDict):
    Widget: _Inner


def _json(path: Path) -> dict[str, list[object]]:
    return cast("dict[str, list[object]]", json.loads(path.read_text(encoding="utf-8")))


@pytest.fixture
def game(tmp_path: Path) -> Path:
    path = tmp_path / "game" / BOOK
    path.parent.mkdir(parents=True)
    Image.new("RGB", (5120, 2160), (200, 180, 150)).save(path)
    return tmp_path / "game"


def test_a_ruler_says_its_length() -> None:
    line = forms.ruler(200)
    assert len(line) == 200
    assert [line[end - 6 : end - 2] for end in (50, 100, 150, 200)] == ["0050", "0100", "0150", "0200"]
    assert "\n" not in line


def test_no_label_holds_a_tag() -> None:
    for letter, lines in forms.GROUPS.items():
        for line in lines:
            assert line.startswith(letter)
            assert "<" not in line.partition(":")[0]


def test_silence_is_a_sound_of_the_game() -> None:
    assert silence(1)[:4] == b"RIFF"


def test_makes_the_campaign_and_the_scenario(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["wording", str(game), str(folder)]) == 0
    mod = folder / TITLE
    place = mod / RESOURCES
    assert (place / f"{TITLE}.aoe2campaign").read_bytes().startswith(b"2.00")
    assert list((mod / SOUNDS).glob("*.wem"))
    intros = _json(place / f"{TITLE}.json")["Scenarios"]
    assert len(intros) == 2
    for mission in intros:
        for sequence in cast("dict[str, _Sequence]", mission).values():
            data = sequence["SequenceItems"][0]["Data"]
            for number in range(1, len(data["Slides"]) + 1):
                assert (mod / WIDGETS / data["SlideImageSequence"].replace("%d", str(number))).is_file()
    title, button = cast("list[_Widget]", _json(place / f"{TITLE}_layout.json")["Widgets"])[:2]
    assert "<b>" in title["Widget"]["Text"]
    assert "<b>" in button["Widget"]["ChildWidgets"][0]["Widget"]["Text"]
    for path in (folder / AOE2, folder / "scenarios" / "1. All forms.aoe2scenario"):
        made = opened(path)
        assert "C1 blue" in made.message_manager.hints
        texts = [effect.message for trigger in made.trigger_manager.triggers for effect in trigger.effects]
        assert any("S1 bold" in (text or "") for text in texts)


def test_writes_no_second_time_and_nothing_without_the_game(
    game: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["wording", str(tmp_path), str(tmp_path / "other")]) == 2
    assert not (tmp_path / "other").exists()
    assert main(["wording", str(game), str(tmp_path / "made")]) == 0
    assert main(["wording", str(game), str(tmp_path / "made")]) == 2
    assert "exists already" in capsys.readouterr().err
