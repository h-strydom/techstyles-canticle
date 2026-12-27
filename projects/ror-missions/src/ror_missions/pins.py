"""Makes the pins of a campaign in its colour, and none of them stays in git.

Most are the blue pins of the installed game, painted. Where the game has none that shows the unit, the pin is drawn
from a figure of AoE1 DE that the repository keeps, in the same size and place as the game's own.
The way to do it, the limits and the colours are those of the owner's older tool (`campaign_maps.py` in
aoe2-de-ror-reimagined), whose screens ran in the game.
"""

import re
from collections.abc import Iterable
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance

from ror_missions.cursor import UnreadableError

STATES = ("Normal", "Hover", "Pressed", "Disabled")
MODE = Path("modes", "Pompeii", "widgetui")
LIST = MODE / "morematerials.json"  # Names each pin of Return of Rome, and the file with its picture.
ENTRY = re.compile(r'"RefName":\s*"(CampaignIcon[A-Za-z]+)",\s*"FileName":\s*"([^"]+)"')
GAME_COLOUR, GREY = "blue", "grey"
HUES = {"red": 0, "orange": 28, "yellow": 52, "green": 120, "cyan": 180, "purple": 280}  # In degrees.
BLUE_FROM, BLUE_TO, STRONG = 138, 181, 76  # What is blue in a pin: its hue between these, and stronger than that.
FULL = 255
# A pin of our own: its size, where the middle of the figure's feet stands, and how bright each state is. The game's
# pins show these measures. The disabled one is grey instead.
DRAWN, FEET = 400, (190, 262)
BRIGHTNESS = {"Normal": 1.0, "Hover": 1.45, "Pressed": 0.7}
GREYED, SUNK = 0.75, 2  # How dark the grey one is, and how far down the pressed one moves.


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


def _state(pin: Image.Image, state: str) -> Image.Image:
    """Give a pin the look that the game's pins have in this state."""
    brightness = BRIGHTNESS.get(state)
    if brightness is None:
        grey = pin.convert("L").point(lambda value: int(value * GREYED))  # pyright: ignore[reportUnknownMemberType] as above
        made = grey.convert("RGB")
    else:
        made = ImageEnhance.Brightness(pin.convert("RGB")).enhance(brightness)
    made.putalpha(pin.getchannel("A"))
    if state != "Pressed":
        return made
    sunk = Image.new("RGBA", made.size, (0, 0, 0, 0))
    sunk.alpha_composite(made, (0, SUNK))
    return sunk


def draw(figure: Path, scale: float, name: str, folder: Path) -> None:
    """Save the four states of a pin of our own."""
    with Image.open(figure) as kept:
        shown = kept.convert("RGBA")
    size = (round(shown.width * scale), round(shown.height * scale))
    shown = shown.resize(size, Image.Resampling.LANCZOS)  # pyright: ignore[reportUnknownMemberType] as above
    pin = Image.new("RGBA", (DRAWN, DRAWN), (0, 0, 0, 0))
    pin.alpha_composite(shown, (FEET[0] - shown.width // 2, FEET[1] - shown.height))
    for state in STATES:
        _state(pin, state).save(folder / file_of(name, state))
