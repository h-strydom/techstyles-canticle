"""Paints the pins of a campaign in its colour. They are the blue pins of the installed game, and stay out of git.

The way to do it, the limits and the colours are those of the owner's older tool (`campaign_maps.py` in
aoe2-de-ror-reimagined), whose screens ran in the game.
"""

import re
from collections.abc import Iterable
from pathlib import Path

from PIL import Image, ImageChops

from ror_missions.cursor import UnreadableError

STATES = ("Normal", "Hover", "Pressed", "Disabled")
MODE = Path("modes", "Pompeii", "widgetui")
LIST = MODE / "morematerials.json"  # Names each pin of Return of Rome, and the file with its picture.
ENTRY = re.compile(r'"RefName":\s*"(CampaignIcon[A-Za-z]+)",\s*"FileName":\s*"([^"]+)"')
GAME_COLOUR, GREY = "blue", "grey"
HUES = {"red": 0, "orange": 28, "yellow": 52, "green": 120, "cyan": 180, "purple": 280}  # In degrees.
BLUE_FROM, BLUE_TO, STRONG = 138, 181, 76  # What is blue in a pin: its hue between these, and stronger than that.
FULL = 255


def painted(name: str, colour: str) -> str:
    """Name a pin in a colour. The game's own name is for the blue one."""
    return name if colour == GAME_COLOUR else f"{name}{colour.title()}"


def file_of(name: str, state: str) -> str:
    return f"{name}{state}.png"


def _between(band: Image.Image, low: int, high: int) -> Image.Image:
    """Say for each pixel whether its value lies between two others: all or nothing."""
    table = [FULL * (low < value < high) for value in range(FULL + 1)]
    return band.point(table)  # pyright: ignore[reportUnknownMemberType] Pillow leaves a part of it without a type


def recoloured(picture: Image.Image, colour: str) -> Image.Image:
    """Turn the blue of a player into another colour, and leave everything else as it is."""
    hue, strength, light = picture.convert("RGB").convert("HSV").split()
    blue = ImageChops.multiply(_between(hue, BLUE_FROM, BLUE_TO), _between(strength, STRONG, FULL + 1))
    if colour == GREY:
        strength.paste(0, mask=blue)
    else:
        hue.paste(round(HUES[colour] / 360 * FULL), mask=blue)
    made = Image.merge("HSV", (hue, strength, light)).convert("RGB")
    made.putalpha(picture.convert("RGBA").getchannel("A"))
    return made


def pictures(names: Iterable[str], colour: str, game: Path) -> dict[tuple[str, str], Path]:
    """Find the picture of each pin in each state in the installed game.

    Raises:
        UnreadableError: the game has no such pin, or nobody knows the colour.
    """
    if colour not in {GAME_COLOUR, GREY, *HUES}:
        raise UnreadableError(f"screens.json asks for pins in {colour}, and nobody knows how to paint them.")
    if colour == GAME_COLOUR:
        return {}
    listed = game / LIST
    text = listed.read_text(encoding="utf-8-sig") if listed.is_file() else ""
    known = {str(entry[1]): str(entry[2]) for entry in ENTRY.finditer(text)}
    found: dict[tuple[str, str], Path] = {}
    for name in names:
        for state in STATES:
            path = game / MODE / known.get(f"{name}{state}", "nothing")
            if not path.is_file():
                raise UnreadableError(
                    f"There is no pin {name}{state} in {game}. Name the folder of the installed AoE2 DE."
                )
            found[name, state] = path
    return found


def paint(found: dict[tuple[str, str], Path], colour: str, folder: Path) -> None:
    """Save each pin in the colour of the campaign."""
    for (name, state), path in found.items():
        with Image.open(path) as picture:
            recoloured(picture, colour).save(folder / file_of(painted(name, colour), state))
