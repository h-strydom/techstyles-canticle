"""`uv run interface-art INSTALLATION FOLDER`: copy the pictures that the shared parts show from an installed game.

Each is shrunk to the size in which it is shown and saved as WebP. Only these pictures are copied (BOR-5).
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from PIL import Image

RESOURCES = "resources/_common/wpfg/resources"
TEXTURES = "widgetui/textures"


@dataclass(frozen=True)
class Picture:
    """One picture: where it is in the installation, and the longest side that it keeps."""

    source: str
    size: int


def _civilisation(name: str) -> Picture:
    return Picture(f"{RESOURCES}/civ_techtree/menu_techtree_{name}.png", 104)


def _map(name: str) -> Picture:
    return Picture(f"{RESOURCES}/mapicons/rm_{name}.png", 256)


def _icon(folder: str, file: str, size: int) -> Picture:
    return Picture(f"{TEXTURES}/ingame/{folder}/{file}", size)


# Every civilisation that a battle can name.
CIVILISATIONS = (
    *(
        "armenians",
        "aztecs",
        "bengalis",
        "berbers",
        "bohemians",
        "britons",
        "bulgarians",
        "burgundians",
    ),
    *(
        "burmese",
        "byzantines",
        "celts",
        "chinese",
        "cumans",
        "danes",
        "dravidians",
        "ethiopians",
        "franks",
    ),
    *(
        "georgians",
        "goths",
        "gurjaras",
        "hindustanis",
        "huns",
        "inca",
        "italians",
        "japanese",
        "jurchens",
    ),
    *(
        "khitans",
        "khmer",
        "koreans",
        "lithuanians",
        "magyars",
        "malay",
        "malians",
        "mapuche",
        "maya",
        "mongols",
    ),
    *(
        "muisca",
        "persians",
        "poles",
        "portuguese",
        "romans",
        "saracens",
        "saxons",
        "shu",
        "sicilians",
        "slavs",
    ),
    *(
        "spanish",
        "tatars",
        "teutons",
        "tupi",
        "turks",
        "varangians",
        "vietnamese",
        "vikings",
        "wei",
        "wu",
    ),
)
# The game has another name for these.
IN_THE_GAME = {"berbers": "berber", "hindustanis": "indians", "maya": "mayans"}
PICTURES: dict[str, Picture] = {
    **{f"civs/{name}": _civilisation(IN_THE_GAME.get(name, name)) for name in CIVILISATIONS},
    "maps/arabia": _map("arabia"),
    "maps/golden-pit": _map("golden-pit"),
    "maps/black-forest": _map("black-forest"),
    "modes/regicide": Picture(f"{RESOURCES}/gamemode/button_image_regicide.png", 176),
    "modes/conquest": Picture(f"{RESOURCES}/Icons/victory.png", 176),
    "icons/crown": Picture(f"{RESOURCES}/campaign/campaign_selection/campaign_icons/crown_gold.png", 64),
    "items/boots": _icon("tech", "067_tracking.DDS", 128),
    "items/compass": _icon("tech", "004_cartography.DDS", 128),
    "items/jerkin": _icon("tech", "116_gambesons.dds", 128),
    "items/glass": _icon("tech", "033_unique_tech_castle.DDS", 128),
    "tech/u46": _icon("units", "046_50730.DDS", 64),
    "menu/background": Picture(f"{RESOURCES}/mainmenu/mainmenu_bg.jpg", 1600),
}


def keep(installation: Path, folder: Path) -> list[str]:
    """Copy each picture and return the names of what was written."""
    for name, picture in PICTURES.items():
        target = folder / f"{name}.webp"
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(installation / picture.source) as image:
            small = image.convert("RGBA")
            small.thumbnail((picture.size, picture.size), Image.Resampling.LANCZOS)
            small.save(target, "WEBP", quality=80, method=6)
    return list(PICTURES)


def main(arguments: list[str] | None = None) -> None:
    """Read the two folders from the command line and copy."""
    parser = argparse.ArgumentParser(description="Copy the pictures of the game that the shared parts show.")
    _ = parser.add_argument("installation", type=Path, help="the folder of Age of Empires II: DE")
    _ = parser.add_argument("folder", type=Path, help="where they go: borrowed/game-art")
    given = parser.parse_args(arguments)
    for name in keep(cast("Path", given.installation), cast("Path", given.folder)):
        print(name)
