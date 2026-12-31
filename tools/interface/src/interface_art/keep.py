"""`uv run interface-art INSTALLATION FOLDER`: copy the pictures that the shared parts show from an installed game.

Each is shrunk to the size in which it is shown and saved as WebP. Only these pictures are copied (BOR-5).
"""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

RESOURCES = "resources/_common/wpfg/resources"
TEXTURES = "widgetui/textures"


@dataclass(frozen=True)
class Picture:
    """One picture: where it is in the installation, and the longest side that it keeps.

    `made` draws a picture that the game does not have out of one that it does.
    """

    source: str
    size: int
    made: Callable[[Image.Image], Image.Image] | None = None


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
# The icon of each civilisation's Castle unit, by the number that the game gives it.
CASTLE_UNITS = (
    *(35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46, 47, 50, 97, 99, 105, 106, 108, 110, 114, 117, 133),
    *(190, 191, 195, 197, 230, 231, 232, 233, 249, 251, 252, 253, 355, 356, 369, 370, 385, 386, 389),
    *(390, 405, 407, 408, 432, 434, 436, 461, 463, 543, 545, 549, 904, 906, 908),
)
# The map icon that stands for a level map with this feature. A gold pit is the Golden Pit's own.
FEATURE_MAPS = {
    "divide-forest": "rm_michi",
    "divide-gold": "rm_mountain_range",
    "divide-stone": "sm_border-stones",
    "divide-cliffs": "rm_ravines",
    "divide-passes": "rm_mountain-pass",
    "pit-stone": "rm_crater",
    "pit-wood": "rm_marketplace",
    "pit-animals": "rm_chaos_pit",
    "pit-mountain": "rm_kilimanjaro",
    "pit-everything": "rm_sacred_springs",
}
# The items of Crucible that have no picture above.
ITEM_ICONS = {
    "quiver": "034_fletching.DDS",
    "stave": "180_recurve_bowman.dds",
    "axe": "070_double-bit_axe.DDS",
    "round": "129_legionary.dds",
    "spurs": "023_chain_barding_armor.DDS",
    "lance": "293_xyston.dds",
    "bridle": "043_light_cavalry.DDS",
    "bow": "179_laminated_bowman.dds",
    "saddle": "110_bloodlines.DDS",
    "powder": "104_heated_shot.DDS",
    "book": "108_heresy.DDS",
    "beads": "131_devotion.dds",
    "barrow": "079_wheelbarrow.DDS",
    "pick": "015_gold_mining.DDS",
    "sickle": "001_heavy_plow.DDS",
    "crook": "137_pastoralism.dds",
    "trowel": "058_guilds.DDS",
    "horn": "076_guard_tower.DDS",
    "mask": "073_fervor.DDS",
    "seal": "107_unique_tech_imperial.DDS",
    "abacus": "109_theocracy.DDS",
    "medal": "105_elite_unique_unit.DDS",
    "helm": "044_champion.DDS",
    "flask": "012_chemistry.DDS",
    "cannon": "009_cannon_galleon.DDS",
    "cradle": "124_supplies.DDS",
    "longarm": "106_halberdier.DDS",
    "guild": "017_forging.DDS",
    "patient": "083_sanctity.DDS",
    "steppe": "111_parthian_tactics.DDS",
    "harvest": "215_start_raid.dds",
    "ledger": "118_arson.DDS",
    "shepherd": "138_domestication.dds",
    "evergreen": "000_crop_rotation.DDS",
    "almanac": "140_fishing_lines.dds",
    "cities": "046_fortified_wall.DDS",
    "wheel": "042_hand_cart.DDS",
    "arrowslit": "119_arrowslits.DDS",
    "midas": "091_conscription.DDS",
    "twin": "010_husbandry.DDS",
    "vow": "093_atonement.DDS",
    "reliquary": "011_faith.DDS",
    "bones": "218_lysanders_mercenaries.dds",
    "own": "183_paragon.dds",
    "muster": "308_emergency_conscription.dds",
    "strongholds": "103_hoardings.DDS",
    "grave": "198_exorcism.dds",
}
# What a boon or a theme of a Crucible run is about: a unit, by the number of its icon, a building or a technology.
SUBJECT_UNITS = {
    "villager": 15,
    "spearman": 31,
    "skirmisher": 20,
    "scout": 64,
    "monk": 33,
    "trebuchet": 28,
    "militia": 8,
    "archer": 17,
    "knight": 1,
    "ram": 74,
    "champion": 72,
    "teutonic_knight": 45,
    "condottiero": 134,
    "hussar": 103,
    "longbowman": 41,
    "onager": 101,
    "elephant": 228,
    "camel": 78,
    "fire_lancer": 457,
    "eagle": 148,
    "steppe_lancer": 273,
    "varangian": 902,
    "conquistador": 106,
    "trade_cart": 34,
    "arbalester": 90,
    "paladin": 2,
}
SUBJECT_BUILDINGS = {
    "barracks": "002",
    "archery_range": "001",
    "stable": "024",
    "siege_workshop": "022",
    "monastery": "012",
    "castle": "007",
    "town_center": "055",
    "watch_tower": "025",
    "stone_wall": "031",
    "mining_camp": "039",
    "farm": "035",
    "blacksmith": "005",
    "university": "033",
    "house": "034",
    "gate": "036",
    "market": "016",
}
SUBJECT_TECHNOLOGIES = {
    "masonry": "013",
    "architecture": "014",
    "wheelbarrow": "079",
    "gold_mining": "015",
    "coinage": "007",
    "blast_furnace": "021",
    "sanctity": "083",
    "guilds": "058",
    "imperial_age": "032",
    "unique": "033",
}
# The pictures of the feats of Crucible, by the name that its list of feats gives them.
FEATS = {
    "war_trophies": _icon("tech", "110_bloodlines.DDS", 104),
    "squires": _icon("tech", "080_squires.DDS", 104),
    "arson": _icon("tech", "118_arson.DDS", 104),
    "swords": Picture(f"{RESOURCES}/campaign/campaign_icon_3swords.png", 104),
    "stone": Picture(f"{RESOURCES}/ingame/icons/tribute_stone.png", 112),
    "villager": _icon("buildings", "028_town_center.DDS", 104),
    "conscription": _icon("tech", "091_conscription.DDS", 104),
    "university": _icon("buildings", "033_university.DDS", 104),
    "relic": _icon("units", "026_50730.DDS", 104),
    "cartography": _icon("tech", "004_cartography.DDS", 104),
    "veteran": _icon("tech", "064_plate_mail_armor.DDS", 104),
    "difficulty": Picture(f"{RESOURCES}/Icons/difficulty.png", 112),
    "modifiers": _icon("icons", "menu_settings_normal.png", 104),
    "scout_ahead": _icon("tech", "069_town_watch.DDS", 104),
    "glory_hound": _icon("tech", "007_coinage.DDS", 104),
    "plunder": _icon("tech", "189_raider.dds", 104),
    "town_center": _icon("buildings", "055_krepost.DDS", 104),
}


def _tunnels(tree: Image.Image) -> Image.Image:
    """Draw two ways through a dark wood: the crowns of the tree of the game in thick rows, bright paths between."""
    crown = tree.resize((256, 256)).crop((96, 0, 224, 128))  # pyright: ignore[reportUnknownMemberType] Pillow leaves it untyped
    mask = crown.convert("L").point([0] * 23 + [255] * 233)  # pyright: ignore[reportUnknownMemberType] Pillow leaves it untyped
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MedianFilter(5))
    crown = ImageEnhance.Brightness(crown).enhance(1.35)
    crown.putalpha(mask)
    wood = Image.new("RGBA", (256, 256), (206, 170, 108, 255))
    ground = ImageDraw.Draw(wood)
    for top, bottom in ((0, 52), (108, 148), (204, 256)):
        ground.rectangle((0, top, 256, bottom), fill=(22, 40, 16, 255))
        size = bottom - top + 14
        small = crown.resize((size, size))  # pyright: ignore[reportUnknownMemberType] Pillow leaves it untyped
        for at, x in enumerate(range(-14, 256, size - 18)):
            mirrored = small.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if at % 2 else small
            wood.alpha_composite(mirrored, (max(x, 0), max(top - 7, 0)))
    return wood


def _roll(folder: str, file: str) -> Picture:
    return _icon(folder, file, 128)


# The pictures of the icons of the map card: what a map rolled.
ROLLS = {
    **{name: _roll("icons", f"resource_{name}.png") for name in ("wood", "food", "gold", "stone")},
    "relics": _roll("units", "026_*"),
    "gold-pile": _roll("units", "014_*"),
    "palisade": _roll("buildings", "030_*"),
    "stone-wall": _roll("buildings", "031_*"),
    "outpost": _roll("buildings", "038_*"),
    "tower": _roll("buildings", "025_*"),
    "castle": _roll("buildings", "007_*"),
    "drop-off": _roll("buildings", "039_*"),
    "military": _roll("buildings", "002_*"),
    "town-center": _roll("buildings", "028_*"),
    "shore-fish": _roll("units", "004_*"),
    "monument": _roll("buildings", "037_*"),
    "ruins": _roll("units", "247_*"),
    "boar": _roll("units", "098_*"),
    "bushes": _roll("buildings", "019_*"),
    "cliffs": Picture(f"{TEXTURES}/menu/mapicons/rm_cliffbound.dds", 128),
    "tunnels": Picture(f"{TEXTURES}/ingame/units/032_*", 128, _tunnels),
}
PICTURES: dict[str, Picture] = {
    **{f"rolls/{name}": picture for name, picture in ROLLS.items()},
    **{f"feats/{name}": picture for name, picture in FEATS.items()},
    **{f"boons/{name}": _icon("units", f"{number:03d}_*", 104) for name, number in SUBJECT_UNITS.items()},
    **{f"boons/{name}": _icon("buildings", f"{number}_*", 104) for name, number in SUBJECT_BUILDINGS.items()},
    **{f"boons/{name}": _icon("tech", f"{number}_*", 104) for name, number in SUBJECT_TECHNOLOGIES.items()},
    **{f"civs/{name}": _civilisation(IN_THE_GAME.get(name, name)) for name in CIVILISATIONS},
    "maps/arabia": _map("arabia"),
    "maps/golden-pit": _map("golden-pit"),
    "maps/black-forest": _map("black-forest"),
    # The maps with levels: one for each thing that can stand in the middle, the nearest of the game's own maps.
    **{f"maps/{name}": Picture(f"{RESOURCES}/mapicons/{file}.png", 256) for name, file in FEATURE_MAPS.items()},
    "modes/regicide": Picture(f"{RESOURCES}/gamemode/button_image_regicide.png", 176),
    "modes/conquest": Picture(f"{RESOURCES}/Icons/victory.png", 176),
    "modes/sudden_death": Picture(f"{RESOURCES}/gamemode/button_image_sudden_death.png", 176),
    # The signs round the map of a rolled battle.
    "signs/walls": _icon("buildings", "031_stone_wall.DDS", 128),
    "signs/palisade": _icon("buildings", "030_palisade.DDS", 128),
    "signs/gate": _icon("buildings", "036_gate.DDS", 128),
    "signs/ponds": _icon("buildings", "013_dock_1.DDS", 128),
    "signs/resources": Picture(f"{RESOURCES}/Icons/resources.png", 112),
    "signs/gold": Picture(f"{RESOURCES}/ingame/icons/tribute_gold.png", 112),
    "signs/wood": Picture(f"{RESOURCES}/ingame/icons/tribute_wood.png", 112),
    "signs/meat": Picture(f"{RESOURCES}/ingame/icons/tribute_food.png", 112),
    # Of what lies across a map or in its middle: a goat, a signpost and a store of goods.
    "signs/hills": _icon("units", "267_50730.DDS", 128),
    "signs/passes": _icon("units", "189_50730.DDS", 128),
    "signs/treasure": _icon("buildings", "053_feitoria.DDS", 128),
    "icons/crown": Picture(f"{RESOURCES}/campaign/campaign_selection/campaign_icons/crown_gold.png", 64),
    "items/boots": _icon("tech", "067_tracking.DDS", 128),
    "items/compass": _icon("tech", "004_cartography.DDS", 128),
    "items/jerkin": _icon("tech", "116_gambesons.dds", 128),
    "items/glass": _icon("tech", "033_unique_tech_castle.DDS", 128),
    **{f"tech/u{number}": _icon("units", f"{number:03d}_*", 64) for number in CASTLE_UNITS},
    # The sign of a unique technology of the Castle Age and of the Imperial Age.
    "tech/t33": _icon("tech", "033_*", 64),
    "tech/t107": _icon("tech", "107_*", 64),
    # The upgrades of the Glory Store.
    **{f"store/{name}": _icon("icons", f"tribute_{name}.png", 104) for name in ("food", "wood", "gold", "stone")},
    "store/villager": _icon("buildings", "028_*", 104),
    "store/house": _icon("buildings", "034_*", 104),
    "store/sheep": _icon("units", "096_*", 104),
    "store/population": _icon("tech", "110_bloodlines.DDS", 104),
    "store/town_center": _icon("buildings", "055_krepost.DDS", 104),
    "store/guard": _icon("units", "008_*", 104),
    "store/strongholds": _icon("tech", "103_hoardings.DDS", 104),
    "store/barracks": _icon("buildings", "002_barracks_1.DDS", 104),
    "store/mason": _icon("buildings", "034_house.DDS", 104),
    "store/tithes": _icon("tech", "003_banking.DDS", 104),
    "store/plunder": _icon("tech", "189_raider.dds", 104),
    "store/trade": _icon("buildings", "089_mule_cart.dds", 104),
    "store/diplomat": _icon("tech", "003_banking.DDS", 104),
    "store/lore": _icon("tech", "058_guilds.DDS", 104),
    "store/cradle": _icon("tech", "124_supplies.DDS", 104),
    "store/archery_range": _icon("buildings", "001_archery_range_3.DDS", 104),
    "store/stable": _icon("buildings", "024_stable_3.DDS", 104),
    "store/siege_workshop": _icon("buildings", "022_siege_workshop_2.DDS", 104),
    "store/castle": _icon("buildings", "007_castle.DDS", 104),
    "store/monastery": _icon("buildings", "012_monastery_4.DDS", 104),
    "store/dock": _icon("buildings", "015_dock_3.DDS", 104),
    "store/age": Picture(f"{TEXTURES}/menu/techtree/techtree_feudal age.png", 104),
    "store/blacksmith": _icon("buildings", "005_blacksmith_2.DDS", 104),
    "store/university": _icon("buildings", "033_university.DDS", 104),
    "store/scriptorium": _icon("tech", "108_heresy.DDS", 104),
    "store/squires": _icon("tech", "080_squires.DDS", 104),
    "store/guild": _icon("tech", "017_forging.DDS", 104),
    "store/sickle": _icon("tech", "001_heavy_plow.DDS", 104),
    "store/woodcutting": _icon("buildings", "040_lumber_camp.DDS", 104),
    "store/mining": _icon("buildings", "039_mining_camp.DDS", 104),
    "store/resources": Picture(f"{RESOURCES}/Icons/resources.png", 104),
    "store/farm": _icon("buildings", "035_farm.DDS", 104),
    "store/cartography": _icon("tech", "004_cartography.DDS", 104),
    "store/trowel": _icon("tech", "058_guilds.DDS", 104),
    "store/faith": _icon("tech", "011_faith.DDS", 104),
    **{f"items/{name}": _icon("tech", file, 128) for name, file in ITEM_ICONS.items()},
    "menu/background": Picture(f"{RESOURCES}/mainmenu/mainmenu_bg.jpg", 1600),
}


def keep(installation: Path, folder: Path) -> list[str]:
    """Copy each picture and return the names of what was written."""
    for name, picture in PICTURES.items():
        target = folder / f"{name}.webp"
        target.parent.mkdir(parents=True, exist_ok=True)
        # A star stands for the part of a file name that only the game knows.
        source = min(installation.glob(picture.source), default=installation / picture.source)
        with Image.open(source) as image:
            small = image.convert("RGBA")
            if picture.made:
                small = picture.made(small)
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
