"""Cuts the figure of a unit or building out of AoE1 DE, in the colour of a player, for a campaign's pin.

The SLP files of units hold one number for each point, which a palette turns into a colour, and a second picture for the
shadow. The way to read them, and the size of a figure in its pin, are those of the owner's older tool
(`campaign_maps.py` in aoe2-de-ror-reimagined), whose screens ran in the game.
"""

import re
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from ror_missions.cursor import UnreadableError
from ror_missions.sprites import unpacked

SPRITES, PALETTES = Path("Assets", "SLP"), Path("Assets", "Palettes")
BOX = (300, 220)  # The largest figure in a pin of 400 x 400.
SHADOW_STRENGTH = 2  # The shadows of the game's pins are solid in the middle, those of AoE1 DE only half.
SHADOW_KIND = 2
EMPTY_ROW = 0x8000
END, OWN_ALPHA = 0x0F, 0x9E
# The orders, by their low four bits. Two more kinds are told by their low two bits: 0 copies, 1 skips.
BIG_COPY, BIG_SKIP, PLAYER_COPY, FILL, PLAYER_FILL, SKIP_SHADOW = 0x02, 0x03, 0x06, 0x07, 0x0A, 0x0B
PLAYER_COLOURS = {"cyan": "teal"}  # Where the game has another name than screens.json.


@dataclass(frozen=True)
class _Frame:
    orders: int
    outline: int
    kind: int
    width: int
    height: int
    hotspot: tuple[int, int]


def _frame(raw: bytes, table: int, number: int) -> _Frame:
    orders, outline, _, kind, width, height, x, y = struct.unpack_from("<IIIIiiii", raw, table + 32 * number)
    return _Frame(orders, outline, kind, width, height, (x, y))


def _count(raw: bytes, place: int) -> tuple[int, int]:
    """Read how many points an order is about, and give the place after it."""
    order = raw[place]
    place += 1
    low = order & 0x0F
    if order == OWN_ALPHA:
        many = 0
    elif order & 3 in {0, 1}:
        many = order >> 2
    elif low in {BIG_COPY, BIG_SKIP}:
        return ((order & 0xF0) << 4) + raw[place], place + 1
    elif low in {PLAYER_COPY, FILL, PLAYER_FILL, SKIP_SHADOW}:
        many = order >> 4
    else:
        raise UnreadableError(f"The picture holds the order {order:#x}, which we do not know.")
    return (many, place) if many else (raw[place], place + 1)


def _decoded(raw: bytes, frame: _Frame, plain: Sequence[bytes], player: Sequence[bytes]) -> bytes:
    """Give the points of a frame, each as the bytes that its number stands for. What is skipped stays zero."""
    size = len(plain[0])
    points = bytearray(frame.width * frame.height * size)
    for row in range(frame.height):
        left, right = struct.unpack_from("<HH", raw, frame.outline + 4 * row)
        if EMPTY_ROW in {left, right}:
            continue
        (place,) = struct.unpack_from("<I", raw, frame.orders + 4 * row)
        at = (row * frame.width + left) * size
        while (order := raw[place]) != END:
            many, place = _count(raw, place)
            low = order & 0x0F
            found = b""
            if order == OWN_ALPHA:  # Points with their own colour: blue, green, red and how solid.
                colours = raw[place : place + 4 * many]
                found = b"".join(
                    colours[each : each + 3][::-1] + colours[each + 3 : each + 4] for each in range(0, 4 * many, 4)
                )
                place += 4 * many
            elif order & 3 == 0 or low in {BIG_COPY, PLAYER_COPY}:
                table = player if low == PLAYER_COPY else plain
                found = b"".join(table[number] for number in raw[place : place + many])
                place += many
            elif low in {FILL, PLAYER_FILL}:
                found = (player if low == PLAYER_FILL else plain)[raw[place]] * many
                place += 1
            points[at : at + len(found)] = found
            at += many * size
    return bytes(points)


def _palette(path: Path) -> list[bytes]:
    """Read a palette in the form of JASC: each colour as red, green, blue and solid."""
    words = path.read_text(encoding="utf-8").split()
    values = [int(word) for word in words[3 : 3 + 3 * int(words[2])]]
    return [bytes((*values[each : each + 3], 255)) for each in range(0, len(values), 3)]


def _numbered(folder: Path, number: int) -> Path:
    """Find the palette that a frame asks for by its number."""
    lines = (folder / "palettes.conf").read_text(encoding="utf-8").splitlines()
    found = (re.match(r"\s*(\d+),\s*(\S+\.pal)", line) for line in lines)
    names = {int(match[1]): match[2] for match in found if match}
    if number not in names:
        raise UnreadableError(f"The game has no palette {number}.")
    return folder / names[number]


def _with_shadow(
    figure: Image.Image, hotspot: tuple[int, int], shadow: Image.Image, under: tuple[int, int]
) -> Image.Image:
    """Lay the figure on its shadow, so that the two points where they stand are one."""
    (x, y), (shadow_x, shadow_y) = hotspot, under
    left, top = min(0, x - shadow_x), min(0, y - shadow_y)
    width = max(figure.width, x - shadow_x + shadow.width) - left
    height = max(figure.height, y - shadow_y + shadow.height) - top
    made = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dark = Image.new("RGBA", shadow.size, (0, 0, 0, 255))
    dark.putalpha(shadow)
    made.alpha_composite(dark, (x - shadow_x - left, y - shadow_y - top))
    made.alpha_composite(figure, (-left, -top))
    return made


def figure(installation: Path, sprite: str, number: int, colour: str) -> Image.Image:
    """Return a picture of a unit or building, cut to what shows and as large as a pin takes it.

    Raises:
        UnreadableError: the game has no such picture or palette, or the file has a form that we do not know.
    """
    found = [path for path in (installation / SPRITES).glob("*") if path.name.casefold() == sprite.casefold()]
    if not found:
        raise UnreadableError(f"There is no {sprite} in {installation / SPRITES}.")
    raw = unpacked(found[0].read_bytes())
    (count,), (table, shadows) = struct.unpack_from("<H", raw, 4), struct.unpack_from("<II", raw, 16)
    if not 0 <= number < count:
        raise UnreadableError(f"There is no picture {number} in {sprite}, only {count}.")
    frame = _frame(raw, table, number)
    palettes = installation / PALETTES
    plain = _palette(_numbered(palettes, frame.kind >> 16))
    player = _palette(palettes / f"playercolor_{PLAYER_COLOURS.get(colour, colour)}.pal")
    drawn = Image.frombytes("RGBA", (frame.width, frame.height), _decoded(raw, frame, plain, player))
    if shadows:
        under = _frame(raw, shadows, number)
        if under.kind >> 24 == SHADOW_KIND:
            alpha = [bytes((min(255, max(0, 255 - 4 * each) * SHADOW_STRENGTH),)) for each in range(256)]
            mask = Image.frombytes("L", (under.width, under.height), _decoded(raw, under, alpha, alpha))
            drawn = _with_shadow(drawn, frame.hotspot, mask, under.hotspot)
    cut = drawn.crop(drawn.getbbox())
    fit = min(BOX[0] / cut.width, BOX[1] / cut.height)
    small = cut.resize((max(1, round(cut.width * fit)), max(1, round(cut.height * fit))), Image.Resampling.LANCZOS)  # pyright: ignore[reportUnknownMemberType] Pillow leaves a part of it without a type
    return small.crop(small.getbbox())  # Making it small can leave an empty edge.
