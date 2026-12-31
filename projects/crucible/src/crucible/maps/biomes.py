"""The looks of a map: ground, trees and animals. Nothing moves, and each animal holds the food of the one it replaces.

Sheep, goats, turkeys and pigs hold 100 food, deer, gazelles, zebras and ibex 140, boar and javelina 340. Which
animals go with which land is from the game's `includes/themes.inc` (read 2026-12-31). Of the grounds and trees only
those of the meadow were seen in the game. There is no snow.
"""

from dataclasses import dataclass

from crucible.maps.dials import Dial

Colour = tuple[int, int, int]


@dataclass(frozen=True)
class Biome:
    """`grounds` are the colours in pictures of grass, lush grass, dry grass, dirt, earth and forest floor."""

    words: str
    grounds: tuple[Colour, ...] = ()
    tree: Colour = (30, 58, 24)


BIOMES: dict[str, Biome] = {
    "meadow": Biome(""),
    "mediterranean": Biome(
        "Mediterranean",
        ((140, 146, 76), (118, 138, 66), (166, 156, 90), (178, 150, 100), (190, 166, 118), (84, 98, 50)),
        (58, 84, 40),
    ),
    "savannah": Biome(
        "Savannah",
        ((174, 154, 76), (150, 142, 66), (190, 164, 86), (170, 126, 70), (184, 142, 88), (112, 104, 46)),
        (84, 82, 28),
    ),
    "desert": Biome(
        "Desert",
        ((214, 186, 128), (196, 172, 112), (224, 198, 142), (182, 146, 98), (170, 132, 90), (140, 134, 80)),
        (46, 110, 52),
    ),
    "jungle": Biome(
        "Jungle",
        ((72, 126, 54), (52, 112, 48), (96, 132, 56), (120, 104, 66), (138, 116, 78), (30, 70, 36)),
        (14, 46, 24),
    ),
    "autumn": Biome(
        "Autumn woods",
        ((128, 134, 62), (108, 128, 56), (160, 138, 66), (156, 116, 66), (172, 136, 88), (116, 70, 34)),
        (168, 82, 26),
    ),
}

BIOME = Dial("biome", {name: biome.words for name, biome in BIOMES.items()}, "meadow")
