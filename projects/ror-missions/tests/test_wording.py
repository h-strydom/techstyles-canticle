"""Makes the test of formatted text with a small book instead of the game's, and reads its files back."""

import json
import re
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import TypedDict, cast

import pytest
from PIL import Image

from ror_missions.book import BOOK
from ror_missions.command import main
from ror_missions.voices import silence, tones
from ror_missions.wording import forms
from ror_missions.wording.mod import ALONE, AOE2, ROME, TITLE, TITLE_AOE2
from scenarios.library import opened

PLAN = Path(__file__).parents[3] / "research/experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md"
COLOUR = "<(" + "|".join(forms.COLOURS) + ")>"
MESSAGES = ("Instructions", "Hints", "Scouts", "History", "Victory", "Loss")
EFFECTS = {20: "Trigger message", 3: "Chat", 37: "Timer", 26: "Name of an object"}
type Texts = dict[str, list[str]]


def _colour_in_the_middle(text: str) -> bool:
    return not text.startswith("<") and re.search(rf"(?s).{COLOUR}", text) is not None


def _lines(start: str) -> Callable[[str], bool]:
    return lambda text: re.search(rf"(?m)^{start}", text) is not None


# What a text must hold, so that the picture of it can fill the cell. A column may need more than one text.
COLUMNS: dict[str, tuple[Callable[[str], bool], ...]] = {
    "Colour start": (lambda text: re.match(COLOUR, text) is not None,),
    "Colour middle": (_colour_in_the_middle,),
    "b": (lambda text: re.search("<b>.+</b>", text) is not None,),
    "i": (lambda text: re.search("<i>.+</i>", text) is not None,),
    "Line feed": (lambda text: "\n" in text,),
    "`\\n`": (lambda text: "\\n" in text,),
    "Lists": (_lines(r"\+ "), _lines("- ")),
    "Variable": (lambda text: f"<{forms.VARIABLE}>" in text,),
    "ō é": (lambda text: "ō" in text, lambda text: "é" in text),
    "Other scripts": (lambda text: "Ж" in text or "大" in text,),
    "Longest whole": (lambda text: re.search(r"\d{4}[\]|]", text) is not None,),
}


def _wanted(place: str, column: str) -> tuple[Callable[[str], bool], ...]:
    """An objective counts as a list only by its own start, because the game may treat that as a mark."""
    if column == "Lists" and place.startswith("Objective"):
        return (lambda text: text.startswith("+ "), lambda text: text.startswith("- "))
    return COLUMNS[column]


class _Data(TypedDict):
    SlideImageSequence: str
    Sound: str
    Slides: list[dict[str, str]]


class _Item(TypedDict):
    Data: _Data


class _Sequence(TypedDict):
    SequenceItems: list[_Item]


class _Intros(TypedDict):
    Scenarios: list[dict[str, _Sequence]]


class _Inner(TypedDict):
    Text: str
    ChildWidgets: "list[_Widget]"


class _Widget(TypedDict):
    Widget: _Inner


class _Screen(TypedDict):
    Widgets: list[_Widget]


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("wording")
    book = folder / "game" / BOOK
    book.parent.mkdir(parents=True)
    Image.new("RGB", (5120, 2160), (200, 180, 150)).save(book, pixel_format="DXT1")
    assert main(["wording", str(folder / "game"), str(folder / "made")]) == 0
    return folder / "made"


def _from_scenario(path: Path, texts: Texts) -> None:
    scenario = opened(path)
    told = scenario.message_manager
    said = (told.instructions, told.hints, told.scouts, told.history, told.victory, told.loss)
    for place, text in zip(("Instructions", "Hints", "Scouts", "History", "Victory", "Loss"), said, strict=True):
        texts[place].append(text)
    for trigger in scenario.trigger_manager.triggers:
        if trigger.display_as_objective:
            texts["Objective in the panel"].append(trigger.description)
            texts["Objective on the screen"].append(trigger.short_description)
        for effect in trigger.effects:
            if effect.effect_type in EFFECTS:
                texts[EFFECTS[effect.effect_type]].append(effect.message or "")
    players = scenario.player_manager.players[2 : scenario.player_manager.active_players + 1]
    texts["Name of a player"] += [player.tribe_name or "" for player in players]


def _from_campaign(place: Path, title: str, texts: Texts) -> None:
    screen = cast("_Screen", json.loads((place / f"{title}_layout.json").read_text(encoding="utf-8")))
    head, *buttons = screen["Widgets"]
    labels = [button["Widget"]["ChildWidgets"][0]["Widget"]["Text"] for button in buttons]
    texts["Campaign title and mission names"] += [head["Widget"]["Text"], *labels]
    intros = cast("_Intros", json.loads((place / f"{title}.json").read_text(encoding="utf-8")))
    for mission in intros["Scenarios"]:
        for name, when in (("IntroSequence", "Slide before"), ("OutroSequence", "Slide after")):
            texts[when] += [slide["String"] for slide in mission[name]["SequenceItems"][0]["Data"]["Slides"]]


def _texts(made: Path, title: str, game_resources: Path, scenarios: list[Path]) -> Texts:
    texts: Texts = defaultdict(list)
    for path in scenarios:
        _from_scenario(path, texts)
    _from_campaign(made / title / game_resources, title, texts)
    return texts


def _table(game: str) -> tuple[list[str], list[str]]:
    """Give the columns and the places of the plan's table of one game."""
    part = PLAN.read_text(encoding="utf-8").split(f"\n### {game}\n\n| Place |")[1].split("\n\n")[0]
    head, _, *rows = part.splitlines()
    columns = [cell.strip() for cell in head.split("|") if cell.strip()]
    return columns, [row.split("|")[1].strip() for row in rows]


@pytest.mark.parametrize("game", ["Return of Rome", "AoE2 DE"])
def test_every_cell_of_the_plan_has_a_text(made: Path, game: str) -> None:
    if game == "AoE2 DE":
        paths = [made / f"{name}.aoe2scenario" for name in ALONE]
        texts = _texts(made, TITLE_AOE2, AOE2.resources, paths)
    else:
        paths = [made / "scenarios" / f"{name}.aoe2scenario" for name in ROME.names]
        texts = _texts(made, TITLE, ROME.resources, paths)
    columns, places = _table(game)
    assert set(columns) == set(COLUMNS)
    assert set(MESSAGES) < set(places)
    empty = [
        f"{place}: {column}"
        for place in places
        for column in columns
        if not all(any(holds(text) for text in texts[place]) for holds in _wanted(place, column))
    ]
    assert empty == []


def test_each_slide_has_its_picture_and_each_show_its_sound(made: Path) -> None:
    for title, game in ((TITLE, ROME), (TITLE_AOE2, AOE2)):
        mod = made / title
        intros = cast("_Intros", json.loads((mod / game.resources / f"{title}.json").read_text(encoding="utf-8")))
        for mission in intros["Scenarios"]:
            for sequence in mission.values():
                data = sequence["SequenceItems"][0]["Data"]
                assert (mod / game.sounds / f"{data['Sound']}.wem").is_file()
                for number in range(1, len(data["Slides"]) + 1):
                    assert (mod / game.widgets / data["SlideImageSequence"].replace("%d", str(number))).is_file()


def test_the_risky_forms_stand_apart(made: Path) -> None:
    clean = opened(made / "scenarios" / f"{ROME.names[0]}.aoe2scenario").message_manager.hints
    risky = opened(made / "scenarios" / f"{ROME.names[2]}.aoe2scenario").message_manager.hints
    assert "<canticle>" not in clean
    assert clean.count("<b>") == clean.count("</b>")
    assert risky.index("H5 unknown tag") < risky.index("U1 angle not closed")


def test_a_ruler_and_a_story_say_their_length() -> None:
    line = forms.ruler(200)
    assert len(line) == 200
    assert [line[end - 6 : end - 2] for end in (50, 100, 150, 200)] == ["0050", "0100", "0150", "0200"]
    assert "\n" not in line
    for length in (450, 3700):
        story = forms.story(length)
        assert len(story) == length
        for found in re.finditer(r"\[(\d{4})\]", story[:-7]):
            assert found.end() <= int(found[1]) <= found.end() + 2


def test_no_label_holds_a_tag() -> None:
    for letter, lines in (forms.CLEAN | forms.RISKY).items():
        for line in lines:
            assert line.startswith(letter)
            assert "<" not in line.partition(":")[0]


def test_the_sounds_of_the_game() -> None:
    assert silence(1)[:4] == b"RIFF"
    sound = tones(8, 4)
    assert len(sound) == len(silence(8))
    assert sound != silence(8)


def test_writes_no_second_time_and_nothing_without_the_game(
    made: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    game = made.parent / "game"
    assert main(["wording", str(tmp_path), str(tmp_path / "other")]) == 2
    assert not (tmp_path / "other").exists()
    assert main(["wording", str(game), str(made)]) == 2
    assert "exists already" in capsys.readouterr().err
