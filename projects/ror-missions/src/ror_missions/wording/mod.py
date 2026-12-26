"""Makes the test: a campaign of two missions for Return of Rome, and one scenario of AoE2 DE with the same texts.

The campaign is written by the parts that write our other campaigns (ror_missions/mod.py).
"""

from dataclasses import replace
from pathlib import Path
from typing import cast

from PIL import Image, ImageDraw, ImageFont

from ror_missions.book import BOOK, in_the_book
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.layout import ENDING, outside_repositories
from ror_missions.mod import (
    RESOURCES,
    SOUNDS,
    WIDGETS,
    Campaign,
    Json,
    Screen,
    campaign_file,
    layout,
    save_json,
    slide,
    slide_show,
)
from ror_missions.voices import silence
from ror_missions.wording import forms
from ror_missions.wording.scenario import SIZE, Panels, coloured_sheets, fill, seats, whole_sheets
from scenarios.library import Scenario, blank, saved
from scenarios.rome import for_rome, set_up

TITLE = "Canticle Text Test"
SOUND = "canticle_text_silence"
AOE2 = f"canticle-text-test-aoe2{ENDING}"
NAMES = ("1. All forms", "2. Colour first")  # The names in the campaign file, which are also file names: no tags.
# What stands on the campaign screen.
SCREEN_TITLE = "<RED>Canticle<DEFAULT> <b>Text</b> Test Ōkuni"
LABELS = (
    "<RED>Red<DEFAULT> <b>bold</b> <i>slant</i> **md**",
    "Ōkuni é \u2019 \u2013 ★\nsecond\\nthird " + "long " * 12,
)
_SCREEN: Screen = {
    "map": 1,
    "colour": "blue",
    "missions": [
        {"at": [400, 300], "icon": "CampaignIconChariot"},
        {"at": [1000, 550], "icon": "CampaignIconChariot"},
    ],
}
CHART = (1500, 850)
PICTURE, GROUND, INK = (1920, 1080), (110, 95, 80), (235, 225, 205)  # A middle tone: dark and light text both show.
WIDE = (230, 250, 1700, 1700)  # The place of the text on most slides.


def _wide(text: str) -> dict[str, Json]:
    return slide(text, rect=WIDE)


def _red_font() -> dict[str, Json]:
    """Use the field `Font`, which some slides of the game have, with a colour that nobody can miss."""
    colour: Json = {"r": 255, "g": 60, "b": 60, "a": 1.0}
    made = _wide("F font field: the whole slide asks for red letters with a red outline")
    made["Font"] = {"TextColor": colour, "TextOutlineColor": colour}
    return made


def intro_slides() -> list[list[dict[str, Json]]]:
    """Give the slides before each mission."""
    first = [_wide(forms.group(letter)) for letter in forms.GROUPS]
    first += [
        _wide(forms.tall(45)),
        _wide(forms.ruler(2500)),
        slide("W small place, 700 by 300:\n" + forms.ruler(500), rect=(2500, 200, 700, 300)),
        _red_font(),
        slide("Q this slide goes on by itself after 5 seconds", seconds=5, rect=WIDE),
    ]
    second = [_wide(forms.coloured_first(colour, "slide")) for colour in ("RED", "BLUE")]
    second += [_wide(f"<b>F bold first: the text starts with a bold tag\nsecond line\n{forms.ruler(200)}")]
    return [first, second]


def outro_slides() -> list[list[dict[str, Json]]]:
    """Give the slides after each victory."""
    return [
        [_wide(forms.coloured_first("YELLOW", "slide after victory")), _wide(forms.sheet(10, 300))],
        [_wide("after the victory of mission 2: " + forms.group("E"))],
    ]


def _pictures(number: int, part: str) -> str:
    return f"textures/campaign/canticle-text-test/{number}/{part}/%d.png"


def _draw(mod: Path, number: int, part: str, count: int) -> None:
    """Draw a plain picture for each slide, which says at the bottom which slide it is."""
    letters = ImageFont.load_default(40)
    for one in range(1, count + 1):
        made = Image.new("RGB", PICTURE, GROUND)
        ImageDraw.Draw(made).text(
            (40, 1030), f"mission {number} {part} slide {one} of {count}", INK, letters, anchor="ls"
        )
        path = mod / WIDGETS / _pictures(number, part).replace("%d", str(one))
        path.parent.mkdir(parents=True, exist_ok=True)
        made.save(path)


def _sequences(mod: Path) -> dict[str, Json]:
    scenarios: list[Json] = []
    for number, (before, after) in enumerate(zip(intro_slides(), outro_slides(), strict=True), start=1):
        shows: dict[str, Json] = {}
        for name, part, slides in (("IntroSequence", "intro", before), ("OutroSequence", "outro", after)):
            _draw(mod, number, part, len(slides))
            shows[name] = slide_show(_pictures(number, part), SOUND, list(slides))
        scenarios.append(shows)
    return {"Scenarios": scenarios}


def _screen(campaign: Campaign) -> dict[str, Json]:
    """Write the campaign screen with our tags in the title and in the names of the missions."""
    labelled = tuple(replace(mission, title=label) for mission, label in zip(campaign.missions, LABELS, strict=True))
    made = layout(replace(campaign, missions=labelled), _SCREEN, CHART)
    title = cast("list[dict[str, dict[str, Json]]]", made["Widgets"])[0]["Widget"]
    title["Text"] = SCREEN_TITLE
    return made


def _scenario(made: Scenario, panels: Panels, path: Path) -> Path:
    fill(made, panels)
    saved(made, path)
    return path


def _campaign(folder: Path, game: Path, missions: list[tuple[str, Path]]) -> Path:
    mod = folder / TITLE
    mod.mkdir()
    place = mod / RESOURCES
    place.mkdir(parents=True)
    listed = tuple(Mission(TITLE, number, name, b"") for number, name in enumerate(NAMES, start=1))
    campaign = Campaign(TITLE, listed, tuple(path for _, path in missions))
    content = campaign_file(TITLE, [(name, path.read_bytes()) for name, path in missions])
    _ = (place / f"{TITLE}.aoe2campaign").write_bytes(content)
    with Image.new("RGB", CHART, GROUND) as chart:
        in_the_book(chart, game).save(place / f"{campaign.slug}.dds", pixel_format="DXT1")
    save_json(place / f"{TITLE}_layout.json", _screen(campaign))
    save_json(place / f"{TITLE}.json", _sequences(mod))
    (mod / SOUNDS).mkdir(parents=True)
    _ = (mod / SOUNDS / f"{SOUND}.wem").write_bytes(silence(1))
    save_json(mod / "info.json", {"Author": "Canticle", "CacheStatus": 0, "Description": "", "Title": TITLE})
    return mod


def make_test(game: Path, folder: Path) -> list[Path]:
    """Save the mod and the scenario of AoE2 DE in a folder, and return both.

    Raises:
        FileExistsError: the test is there already.
        UnreadableError: the game has no book, or the folder lies in a repository.
    """
    folder = folder.resolve()
    outside_repositories(folder / TITLE)
    if not (game / BOOK).is_file():
        raise UnreadableError(f"There is no {BOOK} in {game}. Name the folder of the installed AoE2 DE.")
    for target in (folder / TITLE, folder / AOE2):
        if target.exists():
            raise FileExistsError(f"{target} exists already.")
    parts = folder / "scenarios"
    parts.mkdir(parents=True, exist_ok=True)
    missions: list[tuple[str, Path]] = []
    for name, panels in zip(NAMES, (whole_sheets(), coloured_sheets()), strict=True):
        made = for_rome(SIZE, seats("HITTITE-CIV", "ASSYRIAN-CIV"))
        missions.append((name, _scenario(made, panels, parts / f"{name}{ENDING}")))
    plain = blank()
    set_up(plain, SIZE, seats("", ""))
    other = _scenario(plain, whole_sheets(), folder / AOE2)
    return [_campaign(folder, game, missions), other]
