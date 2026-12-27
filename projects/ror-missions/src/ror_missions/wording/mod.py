"""Makes the test: a campaign for Return of Rome, one for AoE2 DE, and two scenarios of AoE2 DE on their own.

The campaigns are written by the parts that write our other campaigns (ror_missions/mod.py).
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast

from PIL import Image, ImageDraw, ImageFont

from ror_missions.book import BOOK, in_the_book
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.layout import ENDING, outside_repositories
from ror_missions.mod import (
    DATA_SETS,
    RESOURCES,
    SOUNDS,
    WIDGETS,
    Campaign,
    Json,
    campaign_file,
    layout,
    save_json,
    slide_show,
)
from ror_missions.pins import STATES, file_of
from ror_missions.screens import Screen
from ror_missions.voices import silence, tones
from ror_missions.wording import slides
from ror_missions.wording.scenario import SIZE, Kind, clean, coloured, fill, risky, seats
from scenarios.library import Scenario, blank, saved
from scenarios.rome import for_rome, set_up

TITLE, TITLE_AOE2 = "Canticle Text Test", "Canticle Text Test AoE2"
ALONE = ("canticle-text-test-aoe2-clean", "canticle-text-test-aoe2-colour")
CHART = (1500, 850)
PICTURE, GROUND, INK = (1920, 1080), (110, 95, 80), (235, 225, 205)  # A middle tone: dark and light text both show.


@dataclass(frozen=True)
class _Game:
    """Where the game looks for a campaign, and what stands on its screen."""

    title: str
    screen_title: str
    names: tuple[str, ...]  # In the campaign file, where they are also file names: no tags.
    labels: tuple[str, ...]  # On the campaign screen.
    resources: Path
    widgets: Path
    sounds: Path
    data_sets: tuple[int, ...]
    pin: str  # A pin of the game, or one that we draw.


ROME = _Game(
    TITLE,
    "<RED>T <BLUE>Text<DEFAULT> <b>Test</b> Ōkuni",
    ("1. Clean", "2. Colour first", "3. Risky"),
    (
        "<RED>M1 starts red",
        "M2 <BLUE>blue<DEFAULT> <b>bold</b> <i>slant</i>\n+ plus\n- minus \\n two",
        "M3 <Canticle> ō é Ж 大 " + "0050| " * 8,
    ),
    RESOURCES,
    WIDGETS,
    SOUNDS,
    DATA_SETS,
    "CampaignIconChariot",
)
AOE2 = _Game(
    TITLE_AOE2,
    "<RED>T Text Test <Canticle> Ōkuni",
    ("1. Clean", "2. Colour first"),
    (
        "M1 <BLUE>blue<DEFAULT> <b>bold</b> <i>slant</i>\n+ plus\n- minus",
        "M2 line\nfeed \\n two <Canticle> ō é Ж 大 " + "0050| " * 8,
    ),
    Path("resources", "_common", "campaign"),
    Path("widgetui"),
    Path("resources", "_common", "drs", "sounds"),
    (2, 3, 4, 5, 6, 7),  # What the campaign files of the game name.
    "CanticlePin",
)


def _pictures(slug: str, number: int, part: str) -> str:
    return f"textures/campaign/{slug}/{number}/{part}/%d.png"


def _draw(folder: Path, pictures: str, label: str, count: int) -> None:
    """Draw a plain picture for each slide, which says at the bottom which slide it is."""
    letters = ImageFont.load_default(40)
    for one in range(1, count + 1):
        made = Image.new("RGB", PICTURE, GROUND)
        ImageDraw.Draw(made).text((40, 1030), f"{label} slide {one} of {count}", INK, letters, anchor="ls")
        path = folder / pictures.replace("%d", str(one))
        path.parent.mkdir(parents=True, exist_ok=True)
        made.save(path)


def _sequences(mod: Path, game: _Game, slug: str, parts: Sequence[slides.Part]) -> dict[str, Json]:
    scenarios: list[Json] = []
    for number, part in enumerate(parts, start=1):
        shows: dict[str, Json] = {}
        for name, when, made, sound in (
            ("IntroSequence", "intro", part.before, part.sound),
            ("OutroSequence", "outro", part.after, slides.QUIET),
        ):
            pictures = _pictures(slug, number, when)
            _draw(mod / game.widgets, pictures, f"mission {number} {when}", len(made))
            shows[name] = slide_show(pictures, sound, list(made))
        scenarios.append(shows)
    return {"Scenarios": scenarios}


def _screen(campaign: Campaign, game: _Game) -> dict[str, Json]:
    """Write the campaign screen with our tags in the title and in the names of the missions."""
    screen: Screen = {
        "map": 1,
        "colour": "blue",
        "missions": [{"at": [300 + 450 * number, 420], "icon": game.pin} for number in range(len(game.names))],
    }
    labelled = tuple(
        replace(mission, title=label) for mission, label in zip(campaign.missions, game.labels, strict=True)
    )
    made = layout(replace(campaign, missions=labelled), screen, CHART)
    title = cast("list[dict[str, dict[str, Json]]]", made["Widgets"])[0]["Widget"]
    title["Text"] = game.screen_title
    return made


def _own_pins(screen: dict[str, Json], place: Path, pin: str) -> None:
    """Draw a pin of our own, for a game whose pins belong to its campaigns."""
    materials = cast("list[Json]", screen["UserMaterials"])
    for state in STATES:
        Image.new("RGBA", (128, 128), (*INK, 255)).save(place / file_of(pin, state))
        materials.append({"Material": f"{pin}{state}", "FileName": file_of(pin, state), "Blend": "InverseAlpha"})


def _scenario(made: Scenario, kind: Kind, path: Path) -> Path:
    fill(made, kind)
    saved(made, path)
    return path


def _rome(kind: Kind, path: Path) -> Path:
    return _scenario(for_rome(SIZE, seats(kind, "HITTITE-CIV", "ASSYRIAN-CIV")), kind, path)


def _aoe2(kind: Kind, path: Path) -> Path:
    made = blank()
    set_up(made, SIZE, seats(kind, "", ""))
    return _scenario(made, kind, path)


def _campaign(folder: Path, game_folder: Path, game: _Game, made: tuple[list[Path], list[slides.Part]]) -> Path:
    scenarios, parts = made
    mod = folder / game.title
    place = mod / game.resources
    place.mkdir(parents=True)
    listed = tuple(Mission(game.title, number, name, b"") for number, name in enumerate(game.names, start=1))
    campaign = Campaign(game.title, listed, tuple(scenarios))
    files = [(name, path.read_bytes()) for name, path in zip(game.names, scenarios, strict=True)]
    _ = (place / f"{game.title}.aoe2campaign").write_bytes(campaign_file(game.title, files, game.data_sets))
    with Image.new("RGB", CHART, GROUND) as chart:
        in_the_book(chart, game_folder).save(place / f"{campaign.slug}.dds", pixel_format="DXT1")
    screen = _screen(campaign, game)
    if game.pin == AOE2.pin:
        _own_pins(screen, place, game.pin)
    save_json(place / f"{game.title}_layout.json", screen)
    save_json(place / f"{game.title}.json", _sequences(mod, game, campaign.slug, parts))
    (mod / game.sounds).mkdir(parents=True)
    _ = (mod / game.sounds / f"{slides.QUIET}.wem").write_bytes(silence(1))
    if any(part.sound == slides.SHOW for part in parts):
        sound = tones(slides.SOUND_SECONDS, slides.TONE_SECONDS)
        _ = (mod / game.sounds / f"{slides.SHOW}.wem").write_bytes(sound)
    save_json(mod / "info.json", {"Author": "Canticle", "CacheStatus": 0, "Description": "", "Title": game.title})
    return mod


def make_test(game: Path, folder: Path) -> list[Path]:
    """Save both mods and the two scenarios of AoE2 DE in a folder, and return all four.

    Raises:
        FileExistsError: the test is there already.
        UnreadableError: the game has no book, or the folder lies in a repository.
    """
    folder = folder.resolve()
    outside_repositories(folder / TITLE, "The test holds a picture of the game")
    if not (game / BOOK).is_file():
        raise UnreadableError(f"There is no {BOOK} in {game}. Name the folder of the installed AoE2 DE.")
    alone = [folder / f"{name}{ENDING}" for name in ALONE]
    for target in (folder / TITLE, folder / TITLE_AOE2, *alone):
        if target.exists():
            raise FileExistsError(f"{target} exists already.")
    parts = folder / "scenarios"
    parts.mkdir(parents=True, exist_ok=True)
    rome = [
        _rome(kind, parts / f"{name}{ENDING}")
        for name, kind in zip(ROME.names, (clean(), coloured(), risky()), strict=True)
    ]
    aoe2 = [_aoe2(kind, path) for path, kind in zip(alone, (clean(), coloured()), strict=True)]
    return [
        _campaign(folder, game, ROME, (rome, slides.rome())),
        _campaign(folder, game, AOE2, (aoe2, slides.aoe2())),
        *alone,
    ]
