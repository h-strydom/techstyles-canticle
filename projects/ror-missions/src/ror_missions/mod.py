"""Makes a campaign for Return of Rome: a folder for the game's local mods, with missions, screen, intros and voices.

The game reads the screen and the intros only from a mod, and only when the campaign's own name is its file name. The
keys, sizes and places in these files are those of the owner's older tools, which ran in the game. What he learned there
stands in research/old-findings.md, facts 6 to 14.
"""

import json
import shutil
import struct
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from PIL import Image

from ror_missions.about import AUTHOR, description
from ror_missions.book import BOOK, FONT, in_the_book, on_page, sheet
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.kept import load
from ror_missions.layout import short_name
from ror_missions.pages import narrated, pages, turns
from ror_missions.pins import LIST, STATES, file_of, paint, painted, pictures
from ror_missions.spread import Placed, spread
from ror_missions.voices import seconds, voice

VERSION, DATA_SETS = b"2.00", (11,)  # Return of Rome is data set 11 (F-0003).
NAME_BYTES, TEXT_MARK = 256, 0x0A60
RESOURCES = Path("modes", "Pompeii", "resources", "_common", "campaign")
WIDGETS = Path("modes", "Pompeii", "widgetui")
SOUNDS = Path("modes", "Pompeii", "resources", "_common", "drs", "sounds")
PIN, LETTER = 260, 24  # The size of a pin, and the width of a letter in its name.
NAME_BELOW, NAME_ABOVE = -95, -50  # Where the name begins: from the lower edge of the pin, or from the upper one.
STAYS, FADE, APPEARS = 600, 0.2, 1.5  # Seconds. A slide stays so long: the player goes on by himself.
INTRO, VICTORY = 0, 2  # Which of the five texts of a mission.
TEXT_RECT = (230, 400, 1300, 1350)

type Json = str | int | float | list[Json] | dict[str, Json]


class _Pin(TypedDict):
    at: list[float]
    icon: NotRequired[str]  # A pin of Return of Rome, or
    sprite: NotRequired[str]  # a picture of a unit in AoE1 DE, with
    frame: NotRequired[int]  # which of its pictures, and
    scale: NotRequired[float]  # how large it stands in its pin.
    size: NotRequired[int]
    label: NotRequired[str]  # Where the name stands: "below", or "above".


class Screen(TypedDict):
    """The mission whose map shows the whole land, the colour of the pins, and where each mission lies on that map."""

    map: int
    colour: str
    missions: list[_Pin]
    finished: NotRequired[bool]  # Seen in the game and ready to play: `install` takes it without being named.


@dataclass(frozen=True)
class Campaign:
    """A campaign with its finished scenarios."""

    title: str
    missions: tuple[Mission, ...]
    scenarios: tuple[Path, ...]

    @property
    def slug(self) -> str:
        """Return the name for files."""
        return campaign_slug(self.title)


def screen_of(slug: str) -> Screen:
    """Say how the screen of a campaign looks.

    Raises:
        UnreadableError: nobody has said it yet.
    """
    known = cast("dict[str, Screen]", json.loads(Path(__file__).with_name("screens.json").read_text(encoding="utf-8")))
    if slug not in known:
        raise UnreadableError(f"screens.json does not say how the screen of {slug} looks.")
    return known[slug]


def _text(text: str) -> bytes:
    content = text.encode()
    return struct.pack("<HH", TEXT_MARK, len(content)) + content


def campaign_file(name: str, scenarios: list[tuple[str, bytes]], data_sets: tuple[int, ...] = DATA_SETS) -> bytes:
    """Write a campaign file: a list of the scenarios, and behind it their files."""
    head = VERSION + struct.pack(f"<{len(data_sets) + 1}i", len(data_sets), *data_sets)
    head += name.encode().ljust(NAME_BYTES, b"\0") + struct.pack("<i", len(scenarios))
    names = [_text(title) + _text(f"{title}.aoe2scenario") for title, _ in scenarios]
    start = len(head) + sum(struct.calcsize("<ii") + len(each) for each in names)
    for each, (_, content) in zip(names, scenarios, strict=True):
        head += struct.pack("<ii", len(content), start) + each
        start += len(content)
    return head + b"".join(content for _, content in scenarios)


def _letters(size: int, colour: tuple[int, int, int]) -> dict[str, Json]:
    tints: dict[str, Json] = dict(zip("rgba", (*colour, 255), strict=True))
    return {"Font": {"FontIndex": 0, "PointSize": size, "Style": "Normal", "TextColor": tints}}


def _place(x: int, y: int, width: int, height: int) -> dict[str, Json]:
    return {"xorigin": x, "yorigin": y, "width": width, "height": height, "alignment": "TopLeft"}


def placed(campaign: Campaign, screen: Screen, size: tuple[int, int]) -> list[Placed]:
    """Say where each pin and its name lie on the screen, none on another. `size` is that of the map."""
    pins: list[Placed] = []
    for mission, pin in zip(campaign.missions, screen["missions"], strict=True):
        wide, width = pin.get("size", PIN), len(_named(mission)) * LETTER
        name_at = NAME_ABOVE if pin.get("label") == "above" else wide + NAME_BELOW
        pins.append(Placed(on_page((pin["at"][0], pin["at"][1]), size), wide, ((wide - width) // 2, name_at), width))
    return spread(pins)


def _button(number: int, name: str, pin: Placed, icon: str) -> Json:
    size = pin.size
    looks: dict[str, Json] = {
        f"State{state}": {**_letters(34, (42, 10, 82)), "Material": f"{icon}{state}"} for state in STATES
    }
    title: Json = {
        "Type": "CampaignTitle",
        "Name": f"CampaignButton{number}Label",
        "ViewPort": _place(round(pin.name_at[0]), round(pin.name_at[1]), 700, 100),
        "ClippingOverride": "Background",
        "Level": 0,
        "StateMaterials": {"StateNormal": _letters(45, (255, 255, 255))},
        "Text": name,
        "TextAnchor": "TopLeft",
        "ChildWidgets": [],
    }
    x, y = (round(each - size / 2) for each in pin.centre)
    return {
        "Widget": {
            "Type": "Button",
            "Name": f"ScenarioButton{number}",
            "ViewPort": _place(x, y, size, size),
            "Image": _place(0, 0, size, size),
            "StateMaterials": looks,
            "ChildWidgets": [{"Widget": title}],
        }
    }


def layout(campaign: Campaign, screen: Screen, size: tuple[int, int]) -> dict[str, Json]:
    """Write the campaign screen: the book, the title, and a button for each mission."""
    background = f"CampaignBackground{''.join(word.title() for word in campaign.slug.split('-'))}Map"
    title: Json = {
        "Widget": {
            "Type": "Label",
            "Name": "TitleLabel",
            "ViewPort": {**_place(1920, 110, 1000, 100), "alignment": "CentreCentre"},
            "StateMaterials": {"StateNormal": _letters(70, (57, 28, 27))},
            "Text": campaign.title,
            "TextAnchor": "CentreCentre",
            "ChildWidgets": [],
        }
    }
    colour, icons = screen["colour"], _icons(screen)
    buttons = [
        _button(mission.number, _named(mission), pin, painted(icon, colour))
        for mission, pin, icon in zip(campaign.missions, placed(campaign, screen, size), icons, strict=True)
    ]
    own: list[Json] = [
        {"Material": f"{name}{state}", "FileName": file_of(name, state), "Blend": "InverseAlpha"}
        for name in sorted({painted(icon, colour) for icon in icons} - set(icons))
        for state in STATES
    ]
    return {
        "UserMaterials": [{"Material": background, "FileName": f"{campaign.slug}.dds", "Blend": "None"}, *own],
        "BackgroundMaterial": background,
        "Widgets": [title, *buttons],
    }


def _icons(screen: Screen) -> list[str]:
    """Name the pin of each mission.

    Raises:
        UnreadableError: a pin is a picture of AoE1 DE, and nothing draws those yet.
    """
    icons = [pin.get("icon", "") for pin in screen["missions"]]
    if "" in icons:
        raise UnreadableError("screens.json asks for a pin with a picture of AoE1 DE, and we cannot draw one yet.")
    return icons


def _named(mission: Mission) -> str:
    return f"{mission.number}. {mission.title}"


def _sound(slug: str, number: int, which: int) -> str:
    """Name the voice of a mission. All mods share these names with the game, so they say whose they are."""
    return f"canticle_{slug.replace('-', '_')}_{number}_{'intro' if which == INTRO else 'victory'}"


def slide(text: str, *, seconds: int = STAYS, rect: tuple[int, int, int, int] = TEXT_RECT) -> dict[str, Json]:
    """Write one slide of an intro. `rect` is x, y, width and height of the text on a screen of 3840 x 2160."""
    return {
        "Duration": seconds,
        "TextFadeDuration": APPEARS,
        "FadeInTime": FADE,
        "FadeOutTime": FADE,
        "String": text,
        "ImageRect": {"x": 0, "y": 0, "width": 3840, "height": 2160},
        "TextRect": dict(zip(("x", "y", "width", "height"), rect, strict=True)),
    }


def slide_show(pictures: str, sound: str, slides: list[Json]) -> Json:
    """Put slides one after another. The game puts the number of the slide in the place of %d in `pictures`."""
    data: Json = {"SlideImageSequence": pictures, "Sound": sound, "Slides": slides}
    return {"SequenceItems": [{"Type": "SlideShow", "Data": data}]}


def _pictures(slug: str, number: int) -> str:
    """Name the pictures of a mission's intro. The game puts the number of the slide in the place of %d."""
    return f"textures/campaign/{slug}/{number}/intro/%d.png"


def _intro(text: str, mission: str, length: float) -> list[Json]:
    """Put a long text on several slides. A slide turns by itself only while the next one holds what the voice says."""
    made = pages(text, narrated(mission))
    times = turns(made, length)
    stays = [STAYS] * (len(made) - len(times))
    return [slide(page.text, seconds=time) for page, time in zip(made, [*times, *stays], strict=True)]


def intros(campaign: Campaign, texts: Mapping[int, str], kept: Path) -> dict[str, Json]:
    """Write what the game shows before each mission, and after its victory."""
    scenarios: list[Json] = []
    for mission in campaign.missions:
        messages, pictures = load(mission).messages, _pictures(campaign.slug, mission.number)
        length = seconds(kept / "voices" / f"{messages[INTRO]}.mp3")
        before = _intro(texts[messages[INTRO]], short_name(mission), length)
        won = texts[messages[VICTORY]]
        after: list[Json] = [slide(page.text) for page in pages(won, frozenset())]
        shows = {
            name: slide_show(pictures, _sound(campaign.slug, mission.number, which), made)
            for name, which, made in (("IntroSequence", INTRO, before), ("OutroSequence", VICTORY, after))
        }
        scenarios.append(shows)
    return {"Scenarios": scenarios}


def _slide_counts(campaign: Campaign, texts: Mapping[int, str]) -> list[int]:
    """Give for each mission how many slides its intro or its victory has, whichever has more."""
    counts: list[int] = []
    for mission in campaign.missions:
        messages = load(mission).messages
        before = pages(texts[messages[INTRO]], narrated(short_name(mission)))
        counts.append(max(len(before), len(pages(texts[messages[VICTORY]], frozenset()))))
    return counts


def save_json(path: Path, value: dict[str, Json]) -> None:
    _ = path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _draw(
    campaign: Campaign, screen: Screen, sources: tuple[Path, Path], mod: Path, counts: list[int]
) -> tuple[int, int]:
    """Save the pictures, and return the size of the map in the book. Each slide of a mission has its own copy."""
    kept, game = sources
    size = (0, 0)
    for mission, count in zip(campaign.missions, counts, strict=True):
        with Image.open(kept / "maps" / f"{campaign.slug}-{mission.number}.webp") as chart:
            if mission.number == screen["map"]:
                size = chart.size
                book = mod / RESOURCES / f"{campaign.slug}.dds"
                in_the_book(chart, game).save(book, pixel_format="DXT1")
            pictures = str(mod / WIDGETS / _pictures(campaign.slug, mission.number))
            first = Path(pictures.replace("%d", "1"))
            first.parent.mkdir(parents=True)
            sheet(chart, mission.title, kept / "screen", game).save(first)
            for number in range(2, count + 1):
                _ = shutil.copyfile(first, pictures.replace("%d", str(number)))
    return size


def _speak(campaign: Campaign, kept: Path, mod: Path) -> None:
    """Save the narrator's voice for each intro and each victory."""
    (mod / SOUNDS).mkdir(parents=True)
    for mission in campaign.missions:
        for which in (INTRO, VICTORY):
            sound = voice(kept / "voices" / f"{load(mission).messages[which]}.mp3")
            _ = (mod / SOUNDS / f"{_sound(campaign.slug, mission.number, which)}.wem").write_bytes(sound)


def game_files(campaign: str, game: Path) -> list[Path]:
    """Return every file of the installed game that the build of this campaign reads."""
    screen = screen_of(campaign_slug(campaign))
    painted_pins = pictures(_icons(screen), screen["colour"], game)
    listed = [game / LIST] if painted_pins else []
    return [game / BOOK, game / FONT, *listed, *painted_pins.values()]


def check(campaign: str, game: Path) -> None:
    """Look for what a mod needs, before anything is written.

    Raises:
        UnreadableError: the game has no book, font or pin, or nobody has said how the screen of the campaign looks.
    """
    screen = screen_of(campaign_slug(campaign))
    icons = _icons(screen)
    for needed in (BOOK, FONT):
        if not (game / needed).is_file():
            raise UnreadableError(f"There is no {needed} in {game}. Name the folder of the installed AoE2 DE.")
    _ = pictures(icons, screen["colour"], game)


def make(campaign: Campaign, texts: Mapping[int, str], sources: tuple[Path, Path], folder: Path) -> Path:
    """Save the mod in a new folder, and return its path.

    `sources` are the folder with the pictures and voices of AoE1 DE, and the installed AoE2 DE with its book.

    Raises:
        FileExistsError: the mod is there already.
        UnreadableError: nobody has said how the screen of the campaign looks.
    """
    screen, mod = screen_of(campaign.slug), folder / campaign.title
    mod.mkdir(parents=True)
    place = mod / RESOURCES
    place.mkdir(parents=True)
    shows = intros(campaign, texts, sources[0])
    size = _draw(campaign, screen, sources, mod, _slide_counts(campaign, texts))
    paint(pictures(_icons(screen), screen["colour"], sources[1]), screen["colour"], place)
    _speak(campaign, sources[0], mod)
    files = [
        (_named(mission), path.read_bytes())
        for mission, path in zip(campaign.missions, campaign.scenarios, strict=True)
    ]
    _ = (place / f"{campaign.title}.aoe2campaign").write_bytes(campaign_file(campaign.title, files))
    save_json(place / f"{campaign.title}_layout.json", layout(campaign, screen, size))
    save_json(place / f"{campaign.title}.json", shows)
    about = description(campaign.title)
    save_json(mod / "info.json", {"Author": AUTHOR, "CacheStatus": 0, "Description": about, "Title": campaign.title})
    return mod
