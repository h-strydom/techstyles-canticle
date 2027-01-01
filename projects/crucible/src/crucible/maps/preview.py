"""Draws maps as seen from above, one square for each tile, to look at many of them at once."""

import textwrap
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

from crucible.field import DECORATION, Field, Ground, Kind, Thing
from crucible.maps.biomes import BIOMES, Biome

Colour = tuple[int, int, int]

GROUNDS: dict[int, Colour] = {
    Ground.GRASS: (112, 142, 62),
    Ground.GRASS_LUSH: (98, 134, 58),
    Ground.GRASS_DRY: (138, 148, 72),
    Ground.DIRT: (158, 138, 88),
    Ground.EARTH: (176, 148, 96),
    Ground.FOREST: (52, 82, 38),
    Ground.BEACH: (196, 178, 128),
    Ground.WATER: (64, 118, 160),
}
OBJECTS: dict[Kind, Colour] = {
    Kind.TREE: (30, 58, 24),
    Kind.GOLD: (250, 208, 30),
    Kind.STONE: (175, 178, 184),
    Kind.BERRIES: (200, 40, 110),
    Kind.SHEEP: (245, 245, 235),
    Kind.DEER: (176, 100, 40),
    Kind.BOAR: (80, 42, 24),
    Kind.PALISADE: (120, 82, 40),
    Kind.PALISADE_GATE_X: (214, 160, 90),
    Kind.PALISADE_GATE_Y: (214, 160, 90),
    Kind.WALL: (92, 92, 98),
    Kind.FORTIFIED_PALISADE: (86, 52, 22),
    Kind.GATE_X: (222, 222, 228),
    Kind.GATE_Y: (222, 222, 228),
    Kind.RELIC: (255, 150, 245),
    Kind.SHORE_FISH: (190, 225, 245),
    Kind.DEEP_FISH: (150, 200, 235),
    Kind.SITE: (255, 255, 255),
    Kind.CLIFF: (96, 70, 52),
    Kind.ROCK: (130, 122, 110),
    Kind.WOLF: (20, 20, 20),
    Kind.TUFT: (134, 160, 70),
    Kind.PLANT: (80, 118, 50),
    Kind.SHRUB: (70, 110, 46),
    Kind.FERN: (62, 100, 44),
    Kind.DEAD_PLANT: (150, 130, 84),
    Kind.STUMP: (104, 78, 50),
    Kind.BOULDER: (130, 122, 110),
}
PLAYER_COLOURS: tuple[Colour, ...] = (
    (30, 80, 230),
    (220, 40, 40),
    (40, 190, 60),
    (240, 230, 40),
    (40, 210, 220),
    (200, 60, 200),
    (150, 150, 150),
    (245, 140, 20),
)
BACK, TEXT = (24, 24, 26), (230, 230, 230)


@dataclass(frozen=True)
class Shown:
    """A map with what is written above it."""

    field: Field
    lines: tuple[str, ...]


def _shade(colour: Colour, height: int) -> Colour:
    red, green, blue = (min(255, value + 9 * height) for value in colour)
    return red, green, blue


def _box(picture: ImageDraw.ImageDraw, corner: tuple[int, int], size: tuple[int, int], colour: Colour) -> None:
    (left, top), (width, height) = corner, size
    picture.rectangle((left, top, left + width - 1, top + height - 1), fill=colour)


def _draw(picture: ImageDraw.ImageDraw, field: Field, left: int, top: int, scale: float) -> None:
    def at(value: float) -> int:
        return int(value * scale)

    biome = BIOMES[field.biome or "meadow"]
    grounds = GROUNDS | dict(enumerate(biome.grounds))
    for y in range(field.size):
        for x in range(field.size):
            n = y * field.size + x
            ground = field.ground[n] if field.ground else Ground.GRASS
            height = field.heights[n] if field.heights else 0
            colour = _shade(grounds[ground], height)
            _box(picture, (left + at(x), top + at(y)), (at(x + 1) - at(x), at(y + 1) - at(y)), colour)
    for thing in sorted(field.things, key=lambda t: (t.kind not in DECORATION, t.player > 0)):
        _thing(picture, thing, biome, (left, top), scale)


def _thing(picture: ImageDraw.ImageDraw, thing: Thing, biome: Biome, corner: tuple[int, int], scale: float) -> None:
    left, top = corner
    colour = biome.tree if thing.kind is Kind.TREE else OBJECTS.get(thing.kind) or PLAYER_COLOURS[thing.player - 1]
    for x, y in thing.tiles():
        inset = 1 if thing.kind in DECORATION or thing.kind is Kind.TREE else 0
        side = max(1, int((x + 1) * scale) - int(x * scale) - inset)
        _box(picture, (left + int(x * scale), top + int(y * scale)), (side, side), colour)


def sheet(maps: Sequence[Shown], path: Path, *, columns: int = 4, width: int = 480) -> None:
    """Draw maps side by side into one PNG file, each `width` points wide."""
    gap, line_height = 8, 14
    wrapped = [[part for text in shown.lines for part in textwrap.wrap(text, width // 7)] for shown in maps]
    head = line_height * max(map(len, wrapped)) + 6
    rows = (len(maps) + columns - 1) // columns
    image = Image.new("RGB", (columns * (width + gap) + gap, rows * (width + head + gap) + gap), BACK)
    picture = ImageDraw.Draw(image)
    for number, (shown, lines) in enumerate(zip(maps, wrapped, strict=True)):
        row, column = divmod(number, columns)
        left, top = gap + column * (width + gap), gap + row * (width + head + gap)
        for line, text in enumerate(lines):
            picture.text((left, top + line * line_height), text, fill=TEXT, font_size=12)
        _draw(picture, shown.field, left, top + head, width / shown.field.size)
    image.save(path)
