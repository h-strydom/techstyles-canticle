"""Brings what the missions need out of an installed AoE1 DE into `borrowed/aoe1-de/`, and never anything of its AI.

Missions and texts become text files in a form of our own. Pictures become WebP, and the voices stay as they are.
"""

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import TypedDict, cast

from ror_missions.campaigns import Mission, campaign_files, missions_in
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.figures import figure
from ror_missions.kept import as_text, load
from ror_missions.screens import figure_file, screen_of
from ror_missions.sprites import Sprites

CAMPAIGNS = Path("Data", "campaigns.json")
TEXTS = Path("Data", "Localization", "en", "strings.txt")
VOICES = Path("Content", "Voice Over", "en")
PICTURES = Path("Assets", "UI")
QUALITY = 90
# Each file of pictures holds every picture in three sizes, from small to large.
SIZES, MIDDLE, LARGE = 3, 1, 2
INTRO, VICTORY = 0, 2  # Which of the five texts of a mission have a voice that Return of Rome can play.


class _Campaign(TypedDict):
    filename: str
    title_id: int
    desc_id: int
    fileimage: str
    illustration: int
    victorydesc_id: int
    victorybackdropimage: str


@dataclass(frozen=True)
class Kept:
    """A file for the repository."""

    path: Path
    content: bytes


def texts_in(installation: Path) -> dict[int, str]:
    """Read the game's English texts by their number."""
    lines = (installation / TEXTS).read_text(encoding="utf-8-sig").splitlines()
    found = (re.match(r'\s*(\d+)\s*,\s*"(.*)"\s*$', line) for line in lines)
    return {int(match[1]): match[2].replace("\\n", "\n").replace('\\"', '"') for match in found if match}


# The texts say what one sees. A Discovery of the original is a white horse on the ground, ours is the ruins of a stone
# circle (substitutes.md). The narrator still speaks of the horse, and the owner approved the slide so.
_FLAG = "The color of the flag corresponds to the color of the unit that captures the Discovery."
_SEEN = (
    ("Discoveries are in the shape of a white horse\n", "Discoveries are stone circles, ruins around a pool\n"),
    ("the shape of a white horse etched into the ground", "the ruins of a stone circle"),
    ("in the shape of a white horse and can be controlled by", "stone circles and can be controlled by"),
    ("Walk through the Discovery to capture it", "Walk up to the Discovery to capture it"),
    ("must walk through or right next to it", "must walk right up to it"),
    ("a flag will rise above it. " + _FLAG, "you are told of it, and the ruins take your colour."),
)


# Plain slips of the original, outside what the narrator reads.
_SLIPS = (("neutralized or destroyed Upper Egypt", "neutralized or destroyed Lower Egypt"),)


def _as_seen(text: str) -> str:
    for said, meant in (*_SEEN, *_SLIPS):
        text = text.replace(said, meant)
    return text


def kept_texts(installation: Path) -> dict[int, str]:
    """Read the texts of the game or of the repository, or nothing when there are none."""
    kept = installation / "texts.json"
    if kept.is_file():
        found = cast("dict[str, str]", json.loads(kept.read_text(encoding="utf-8")))
        return {int(number): _as_seen(text) for number, text in found.items()}
    return texts_in(installation) if (installation / TEXTS).is_file() else {}


def _webp(sprites: Sprites, number: int) -> bytes:
    file = BytesIO()
    sprites.picture(number).save(file, "WEBP", quality=QUALITY, method=6)
    return file.getvalue()


def _sprites(folder: Path, name: str) -> Sprites:
    """Open a file of pictures. Its ending is written in both ways in the game."""
    found = [path for path in folder.glob("*") if path.name.casefold() == f"{name}.slp".casefold()]
    if not found:
        raise UnreadableError(f"There is no {name}.slp in {folder}.")
    return Sprites(found[0].read_bytes())


def _pictures(installation: Path, slug: str, campaign: _Campaign, missions: int) -> Iterator[Kept]:
    """Give the map of each mission, and the picture of the victory."""
    maps = _sprites(installation / PICTURES / "images" / "maps", campaign["fileimage"])
    if maps.count != missions * SIZES:
        raise UnreadableError(f"{campaign['fileimage']} has {maps.count} pictures for {missions} missions.")
    for number in range(missions):
        yield Kept(Path("maps", f"{slug}-{number + 1}.webp"), _webp(maps, number * SIZES + LARGE))
    victory = _sprites(installation / PICTURES / "backdrops" / "campaigns", campaign["victorybackdropimage"])
    yield Kept(Path("victories", f"{slug}.webp"), _webp(victory, MIDDLE))


def _figures(installation: Path, slug: str) -> Iterator[Kept]:
    """Give the figures for the pins that the game of Return of Rome has none for.

    A campaign that screens.json does not list has none.
    """
    try:
        screen = screen_of(slug)
    except UnreadableError:
        return
    for pin in screen["missions"]:
        if "sprite" in pin:
            file = BytesIO()
            drawn = figure(installation, pin["sprite"], pin.get("frame", 0), screen["colour"])
            drawn.save(file, "WEBP", lossless=True, method=6)
            yield Kept(figure_file(pin, screen["colour"]), file.getvalue())


def _screen(installation: Path) -> Iterator[Kept]:
    """Give the paper behind the text of a mission, and the frame around its map."""
    folder = installation / PICTURES / "backdrops"
    yield Kept(Path("screen", "paper.webp"), _webp(_sprites(folder, "backgroundcampaign"), MIDDLE))
    yield Kept(Path("screen", "frame.webp"), _webp(_sprites(folder, "scenariomapborder"), LARGE))


def _voices(installation: Path, messages: tuple[int, ...]) -> Iterator[Kept]:
    for which in (INTRO, VICTORY):
        name = f"{messages[which]}.mp3"
        yield Kept(Path("voices", name), (installation / VOICES / name).read_bytes())


def _json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode()


def needed(installation: Path) -> Iterator[Kept]:
    """Give every file that the repository keeps.

    Raises:
        UnreadableError: the installation lacks something, or a file has a form that we do not know.
    """
    texts, wanted = texts_in(installation), dict[int, str]()
    raw = cast("dict[str, list[_Campaign]]", json.loads((installation / CAMPAIGNS).read_text(encoding="utf-8")))
    known = {each["filename"]: each for each in raw["campaigns"]}
    listed: list[dict[str, object]] = []
    illustrations = _sprites(installation / PICTURES / "images", "campaignillustrations")

    def want(number: int) -> int:
        if number not in texts:
            raise UnreadableError(f"The game has no text {number}.")
        wanted[number] = texts[number]
        return number

    for path in campaign_files(installation):
        campaign, missions = known[path.stem], list[Mission](missions_in(path))
        slug = campaign_slug(missions[0].campaign)
        for mission in missions:
            yield Kept(Path("missions", f"{slug}-{mission.number}.json"), as_text(mission).encode())
            messages = load(mission).messages
            for number in messages:
                _ = want(number)
            yield from _voices(installation, messages)
        yield from _pictures(installation, slug, campaign, len(missions))
        yield from _figures(installation, slug)
        yield Kept(Path("campaigns", f"{slug}.webp"), _webp(illustrations, campaign["illustration"] + MIDDLE))
        listed.append(
            {
                "folder": slug,
                "title": want(campaign["title_id"]),
                "about": want(campaign["desc_id"]),
                "victory": want(campaign["victorydesc_id"]),
                "missions": len(missions),
            }
        )
    yield from _screen(installation)
    yield Kept(Path("campaigns.json"), _json(listed))
    yield Kept(Path("texts.json"), _json({str(number): wanted[number] for number in sorted(wanted)}))


def keep(installation: Path, folder: Path) -> tuple[int, int]:
    """Save the files, and return how many there are and how many bytes they have."""
    weights: dict[Path, int] = {}
    for each in needed(installation):
        target = folder / each.path
        target.parent.mkdir(parents=True, exist_ok=True)
        _ = target.write_bytes(each.content)
        weights[target] = len(each.content)
    return len(weights), sum(weights.values())
